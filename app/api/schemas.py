from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class DocumentBase(BaseModel):
    title: str
    content: str

class DocumentCreate(DocumentBase):
    pass

class DocumentResponse(DocumentBase):
    id: str
    created_at: datetime
    
    class Config:
        from_attributes = True

class SearchQuery(BaseModel):
    query: str
    user_id: str

class SearchResult(BaseModel):
    id: str
    title: str
    content: str
    similarity_score: float
    
class SearchResponse(BaseModel):
    results: List[SearchResult]
    query: str
    total_results: int