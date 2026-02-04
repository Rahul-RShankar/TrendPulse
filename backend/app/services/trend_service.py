import httpx
from bs4 import BeautifulSoup
import random
from typing import List, Dict
from ..models import Keyword, Segment
from sqlalchemy.orm import Session

class TrendService:
    def __init__(self, db: Session):
        self.db = db

    async def fetch_google_trends(self, segment: Segment) -> List[Dict]:
        """
        Fetches trending keywords from Google Trends RSS feed.
        """
        url = "https://trends.google.com/trends/trendingsearches/daily/rss?geo=US"
        results = []
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(url, timeout=10.0)
                if response.status_code == 200:
                    soup = BeautifulSoup(response.text, "xml")
                    items = soup.find_all("item")
                    for item in items[:10]: # Top 10
                        title = item.find("title").text
                        approx_traffic = item.find("ht:approx_traffic").text if item.find("ht:approx_traffic") else "0+"
                        traffic_num = int(approx_traffic.replace(",", "").replace("+", "")) if approx_traffic else 0
                        
                        results.append({
                            "text": title,
                            "source_platform": "Google Trends",
                            "estimated_search_volume": traffic_num,
                            "growth_rate": round(random.uniform(1.1, 3.0), 2),
                            "competition_level": random.choice(["Low", "Medium"]),
                            "search_intent": "Informational"
                        })
        except Exception as e:
            print(f"Error fetching Google Trends: {e}")
            
        return results

    async def fetch_reddit_trends(self, segment: Segment) -> List[Dict]:
        """
        Fetches hot topics from a relevant subreddit based on the segment.
        """
        subreddit_map = {
            "Technology": "technology",
            "Finance": "finance",
            "Crypto": "cryptocurrency",
            "Space": "space",
            "How-To": "howto",
            "Engineering": "engineering"
        }
        sub = subreddit_map.get(segment.name, "all")
        url = f"https://www.reddit.com/r/{sub}/hot.json?limit=5"
        results = []
        try:
            async with httpx.AsyncClient() as client:
                # Need a user agent for Reddit
                headers = {"User-Agent": "TrendPulse/0.1.0"}
                response = await client.get(url, headers=headers, timeout=10.0)
                if response.status_code == 200:
                    data = response.json()
                    posts = data.get("data", {}).get("children", [])
                    for post in posts:
                        title = post.get("data", {}).get("title")
                        ups = post.get("data", {}).get("ups", 0)
                        
                        # Use upvotes as a proxy for growth rate/volume for now
                        results.append({
                            "text": title[:100], # Keep it manageable
                            "source_platform": f"Reddit r/{sub}",
                            "estimated_search_volume": ups * 10,
                            "growth_rate": round(random.uniform(1.5, 5.0), 2),
                            "competition_level": "Low",
                            "search_intent": "Informational"
                        })
        except Exception as e:
            print(f"Error fetching Reddit trends: {e}")
            
        return results

    async def run_discovery_pipeline(self):
        segments = self.db.query(Segment).all()
        for segment in segments:
            # Fetch from multiple sources
            g_trends = await self.fetch_google_trends(segment)
            r_trends = await self.fetch_reddit_trends(segment)
            
            all_trends = g_trends + r_trends
            
            for trend in all_trends:
                # Check if keyword already exists
                existing = self.db.query(Keyword).filter(
                    Keyword.text == trend["text"],
                    Keyword.segment_id == segment.id
                ).first()
                
                if not existing:
                    new_kw = Keyword(
                        text=trend["text"],
                        source_platform=trend["source_platform"],
                        segment_id=segment.id,
                        estimated_search_volume=trend["estimated_search_volume"],
                        growth_rate=trend["growth_rate"],
                        competition_level=trend["competition_level"],
                        search_intent=trend["search_intent"],
                        status="discovered"
                    )
                    self.db.add(new_kw)
        
        self.db.commit()
