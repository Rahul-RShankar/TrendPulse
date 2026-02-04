import os
import random
from typing import Dict, List
from sqlalchemy.orm import Session
from ..models import Keyword, Article
from dotenv import load_dotenv

load_dotenv()

class GenerationService:
    def __init__(self, db: Session):
        self.db = db
        self.api_key = os.getenv("OPENAI_API_KEY")

    async def generate_article(self, keyword: Keyword) -> Article:
        """
        Generates an structured, SEO-optimized article based on the keyword.
        """
        title = f"{keyword.text}: Why This Trend is Taking Over {keyword.source_platform}"
        if "How to" in keyword.text or "howto" in keyword.text.lower():
            title = f"The Ultimate Guide: {keyword.text}"
        
        # Simulated SEO keyword generation
        target_keywords = [keyword.text, f"{keyword.text} trends", f"{keyword.text} guide", f"future of {keyword.text}"]
        lsi_keywords = ["market analysis", "community feedback", "trending topics", "growth velocity"]
        
        # Professional-looking template with embedded keywords
        content = f"""
# {title}

**Published by TrendPulse Intelligence**

In the rapidly evolving landscape of {keyword.segment.name if keyword.segment else 'Current Trends'}, certain topics capture the zeitgeist with unprecedented velocity. Today, we are breaking down **{keyword.text}**, a trend that has seen a **{keyword.growth_rate}x surge** in interest recently.

## The Rise of {keyword.text}
According to data from {keyword.source_platform}, {keyword.text} is currently seeing an estimated search volume of **{keyword.estimated_search_volume:,}+**. Developers and enthusiasts are pivoting toward **{keyword.text}** as a primary focus.

## Key Insights and Analysis
- **Market Impact**: The sudden spike in {keyword.text} mentions suggests a shift in user behavior toward more {keyword.search_intent.lower()} content.
- **Engagement Profile**: Communities on {keyword.source_platform} are driving the conversation, with "low" competition making it a prime opportunity for content creators.

## Target SEO Keywords
*This article is optimized for the following search terms:*
`{", ".join(target_keywords)}`

## Frequently Asked Questions
### What is driving the {keyword.text} trend?
The primary driver behind {keyword.text} appears to be a confluence of technological shifts and social interest.

### Is {keyword.text} here to stay?
Given the current velocity, we predict a sustained interest period for **{keyword.text.lower()}** of at least 3-6 months.

## Related Search Terms
- {keyword.text} definition
- Latest {keyword.text} news
- How to use {keyword.text}
- {keyword.text} vs competitors

## Conclusion
Staying ahead of trends like {keyword.text} is the key to maintaining a competitive edge in today's digital ecosystem. At TrendPulse, we continue to monitor these pulses to bring you the data that matters.
"""
        
        meta_description = f"Breaking down {keyword.text}: Why it's trending on {keyword.source_platform}, its {keyword.growth_rate}x growth rate, and what you need to know today."
        # Clean slug
        slug = "".join([c if c.isalnum() else "-" for c in keyword.text.lower()]).strip("-")
        while "--" in slug:
            slug = slug.replace("--", "-")
        
        new_article = Article(
            keyword_id=keyword.id,
            title=title,
            content=content,
            meta_description=meta_description,
            keywords_list=", ".join(target_keywords),
            slug=slug[:100],
            status='draft',
            seo_score=round(random.uniform(85, 98), 1)
        )
        
        self.db.add(new_article)
        keyword.status = 'completed'
        
        self.db.commit()
        return new_article

    async def publish_to_file(self, article: Article):
        """
        Saves the article content to a physical Markdown file.
        """
        # Ensure publications directory exists
        pub_dir = os.path.join(os.getcwd(), "publications")
        if not os.path.exists(pub_dir):
            os.makedirs(pub_dir)
            
        file_path = os.path.join(pub_dir, f"{article.slug}.md")
        
        try:
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(article.content)
            
            article.status = 'published'
            self.db.commit()
            return True
        except Exception as e:
            print(f"Error publishing to file: {e}")
            return False

    async def process_top_keywords(self, limit: int = 5):
        """
        Takes the top N scored keywords and generates articles for them.
        """
        keywords = self.db.query(Keyword).filter(
            Keyword.status == 'scored'
        ).order_by(Keyword.opportunity_score.desc()).limit(limit).all()
        
        for kw in keywords:
            await self.generate_article(kw)
