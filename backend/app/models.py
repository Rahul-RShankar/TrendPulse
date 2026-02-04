from sqlalchemy import Column, Integer, String, Text, Float, Enum, TIMESTAMP, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from .database import Base

class Segment(Base):
    __tablename__ = "segments"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), unique=True, index=True, nullable=False)
    description = Column(Text)
    created_at = Column(TIMESTAMP, server_default=func.now())

    keywords = relationship("Keyword", back_populates="segment")

class Keyword(Base):
    __tablename__ = "keywords"

    id = Column(Integer, primary_key=True, index=True)
    text = Column(String(255), index=True, nullable=False)
    source_platform = Column(String(50), nullable=False)
    segment_id = Column(Integer, ForeignKey("segments.id"))
    estimated_search_volume = Column(Integer)
    growth_rate = Column(Float)
    competition_level = Column(String(50))
    search_intent = Column(String(50))
    opportunity_score = Column(Float)
    status = Column(Enum('discovered', 'scoring', 'scored', 'rejected', 'article_queued', 'completed'), default='discovered')
    discovered_at = Column(TIMESTAMP, server_default=func.now())

    segment = relationship("Segment", back_populates="keywords")
    articles = relationship("Article", back_populates="keyword")

class Article(Base):
    __tablename__ = "articles"

    id = Column(Integer, primary_key=True, index=True)
    keyword_id = Column(Integer, ForeignKey("keywords.id"))
    title = Column(String(255))
    content = Column(Text)
    meta_description = Column(Text)
    keywords_list = Column(Text) # Added for SEO target terms
    slug = Column(String(255), unique=True)
    header_hierarchy = Column(JSON)
    schema_markup = Column(JSON)
    status = Column(Enum('draft', 'review', 'published', 'archived'), default='draft')
    seo_score = Column(Float)
    published_at = Column(TIMESTAMP, nullable=True)
    created_at = Column(TIMESTAMP, server_default=func.now())

    keyword = relationship("Keyword", back_populates="articles")
