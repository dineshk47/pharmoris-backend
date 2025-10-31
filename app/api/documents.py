import logging
from fastapi import APIRouter, Depends, HTTPException, Request,Form
from sqlalchemy.orm import Session
from typing import List
import numpy as np

from app.database import get_db
from app.models.models import Document
from app.api.schemas import SearchQuery, SearchResponse, SearchResult, DocumentResponse
from app.services.embedding import embedding_service
from app.services.audit import AuditService
from sqlalchemy import text

router = APIRouter()

@router.post("/documents/search", response_model=SearchResponse)
async def search_documents(
    search_query: SearchQuery,
    request: Request,
    db: Session = Depends(get_db)
):
    """
    Search documents using cosine similarity on vector embeddings.
    Returns top 3 most similar documents.
    """
    try:
        query_embedding = embedding_service.generate_embedding(search_query.query)
        
        client_ip = request.client.host
        
        AuditService.log_action(
            db=db,
            user_id=search_query.user_id,
            action="SEARCH",
            resource_type="DOCUMENT",
            ip_address=client_ip
        )
        
        embedding_str = f"[{','.join(map(str, query_embedding))}]"        
        query_text = text(f"""
        SELECT id, title, content, 
               1 - (embedding <=> '{embedding_str}'::vector) as similarity_score
        FROM documents 
        WHERE embedding IS NOT NULL
        ORDER BY embedding <=> '{embedding_str}'::vector
        LIMIT 3;
        """)
        
        result = db.execute(query_text)
        rows = result.fetchall()
        
        search_results = []
        for row in rows:
            search_results.append(SearchResult(
                id=str(row[0]),
                title=row[1],
                content=row[2],
                similarity_score=float(row[3])
            ))
        
        return SearchResponse(
            results=search_results,
            query=search_query.query,
            total_results=len(search_results)
        )
        
    except Exception as e:
        AuditService.log_action(
            db=db,
            user_id=search_query.user_id,
            action="SEARCH_ERROR",
            resource_type="DOCUMENT",
            resource_id=str(e),
            ip_address=client_ip
        )
        raise HTTPException(status_code=500, detail=f"Search failed: {str(e)}")


@router.post("/documents", response_model=dict)
async def create_document(
    request: Request,
    db: Session = Depends(get_db),
    title: str = Form(...),
    content: str = Form(...),
    user_id: str = Form(...)
):
    """Create a new document and trigger embedding generation."""
    try:
        document = Document(title=title, content=content)
        db.add(document)
        db.commit()
        db.refresh(document)
        
        AuditService.log_action(
            db=db,
            user_id=user_id,
            action="CREATE",
            resource_type="DOCUMENT",
            resource_id=str(document.id),
            ip_address=request.client.host
        )
        
        try:
            text_to_embed = f"{document.title} {document.content}"
            embedding = embedding_service.generate_embedding(text_to_embed)
            document.embedding = embedding
            db.commit()
            logging.info(f"Generated embedding for document {document.id}")
        except Exception as e:
            logging.error(f"Error generating embedding: {e}")
        
        return {"id": str(document.id), "message": "Document created, embedding generation queued"}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Document creation failed: {str(e)}")

@router.get("/documents", response_model=List[DocumentResponse])
async def get_all_documents(
    request: Request,
    db: Session = Depends(get_db),
    user_id: str = "anonymous"
):
    """Get all documents in the database."""
    try:
        AuditService.log_action(
            db=db,
            user_id=user_id,
            action="LIST",
            resource_type="DOCUMENT",
            ip_address=request.client.host
        )
        
        documents = db.query(Document).order_by(Document.created_at.desc()).all()
        
        result = []
        for doc in documents:
            result.append(DocumentResponse(
                id=str(doc.id),
                title=doc.title,
                content=doc.content,
                created_at=doc.created_at
            ))
        
        return result
        
    except Exception as e:
        AuditService.log_action(
            db=db,
            user_id=user_id,
            action="LIST_ERROR",
            resource_type="DOCUMENT",
            resource_id=str(e),
            ip_address=request.client.host
        )
        raise HTTPException(status_code=500, detail=f"Failed to retrieve documents: {str(e)}")