from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List
from . import models, database, services
from .services.trend_service import TrendService
from .services.scoring_service import ScoringService
from .services.generation_service import GenerationService

app = FastAPI(title="TrendPulse API", version="0.1.0")

# CORS setup
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For MVP, allow all. Change to specific origins in production.
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create tables
models.Base.metadata.create_all(bind=database.engine)

# Seed initial segments if they don't exist
def seed_segments():
    db = database.SessionLocal()
    try:
        if db.query(models.Segment).count() == 0:
            initial_segments = [
                models.Segment(name='Technology', description='Latest in tech, gadgets, and software'),
                models.Segment(name='Finance', description='Stock market, personal finance, and economy'),
                models.Segment(name='Crypto', description='Cryptocurrency, blockchain, and Web3'),
                models.Segment(name='Space', description='Space exploration, astronomy, and aerospace'),
                models.Segment(name='How-To', description='General guides and tutorials'),
                models.Segment(name='Engineering', description='Civil, mechanical, electrical engineering trends')
            ]
            db.bulk_save_objects(initial_segments)
            db.commit()
    finally:
        db.close()

seed_segments()

@app.get("/")
async def root():
    return {"message": "Welcome to TrendPulse API"}

@app.get("/keywords", response_model=List[dict])
def get_keywords(db: Session = Depends(database.get_db)):
    keywords = db.query(models.Keyword).all()
    return [
        {
            "id": k.id,
            "text": k.text,
            "source": k.source_platform,
            "score": k.opportunity_score,
            "status": k.status,
            "segment": k.segment.name if k.segment else None
        } for k in keywords
    ]

@app.get("/articles", response_model=List[dict])
def get_articles(db: Session = Depends(database.get_db)):
    articles = db.query(models.Article).all()
    return [
        {
            "id": a.id,
            "title": a.title,
            "status": a.status,
            "slug": a.slug,
            "content": a.content,
            "keywords": a.keywords_list,
            "published_at": a.published_at
        } for a in articles
    ]

@app.get("/segments", response_model=List[dict])
def get_segments(db: Session = Depends(database.get_db)):
    segments = db.query(models.Segment).all()
    results = []
    for s in segments:
        # Get published articles for this segment
        published_articles = db.query(models.Article).join(models.Keyword).filter(
            models.Keyword.segment_id == s.id,
            models.Article.status == 'published'
        ).all()
        
        results.append({
            "id": s.id,
            "name": s.name,
            "description": s.description,
            "published_articles": [
                {"id": a.id, "title": a.title, "slug": a.slug} for a in published_articles
            ]
        })
    return results

@app.post("/pipeline/run")
async def run_pipeline(db: Session = Depends(database.get_db)):
    """
    Triggers the full pipeline: Fetch -> Score -> Generate
    """
    trend_svc = TrendService(db)
    scoring_svc = ScoringService(db)
    gen_svc = GenerationService(db)
    
    # 1. Discovery
    await trend_svc.run_discovery_pipeline()
    
    # 2. Scoring
    scoring_svc.process_queued_keywords()
    
    # 3. Generation
    await gen_svc.process_top_keywords(limit=3)
    
    return {"status": "success", "message": "Pipeline completed"}

@app.post("/keywords/{keyword_id}/generate")
async def generate_single_article(keyword_id: int, db: Session = Depends(database.get_db)):
    kw = db.query(models.Keyword).filter(models.Keyword.id == keyword_id).first()
    if not kw:
        raise HTTPException(status_code=404, detail="Keyword not found")
    
    gen_svc = GenerationService(db)
    article = await gen_svc.generate_article(kw)
    return {"status": "success", "article_id": article.id}

@app.post("/articles/{article_id}/publish")
async def publish_article(article_id: int, db: Session = Depends(database.get_db)):
    art = db.query(models.Article).filter(models.Article.id == article_id).first()
    if not art:
        raise HTTPException(status_code=404, detail="Article not found")
    
    gen_svc = GenerationService(db)
    success = await gen_svc.publish_to_file(art)
    if success:
        return {"status": "success", "message": f"Published to publications/{art.slug}.md"}
    else:
        raise HTTPException(status_code=500, detail="Failed to publish to file")
