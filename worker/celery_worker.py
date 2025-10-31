from worker.celery_app import celery_app
import sys
import os

# Add the parent directory to the path so we can import from app
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import SessionLocal
from app.models.models import Document
from app.services.embedding import embedding_service

@celery_app.task(name='generate_embedding_task')
def generate_embedding_task(document_id: str):
    """
    Celery task to generate and store embedding for a document.
    """
    db = SessionLocal()
    try:
        document = db.query(Document).filter(Document.id == document_id).first()
        if not document:
            return f"Document {document_id} not found"
        
        text_to_embed = f"{document.title} {document.content}"
        embedding = embedding_service.generate_embedding(text_to_embed)
        
        document.embedding = embedding
        db.commit()
        
        return f"Embedding generated for document {document_id}"
        
    except Exception as e:
        db.rollback()
        return f"Error generating embedding for document {document_id}: {str(e)}"
    finally:
        db.close()

@celery_app.task(name='batch_generate_embeddings')
def batch_generate_embeddings_task():
    """
    Batch task to generate embeddings for documents that don't have them.
    """
    db = SessionLocal()
    try:
        documents = db.query(Document).filter(Document.embedding.is_(None)).limit(100).all()
        
        if not documents:
            return "No documents need embedding generation"
        
        texts = [f"{doc.title} {doc.content}" for doc in documents]
        embeddings = embedding_service.generate_embeddings(texts)
        
        for doc, embedding in zip(documents, embeddings):
            doc.embedding = embedding
        
        db.commit()
        return f"Generated embeddings for {len(documents)} documents"
        
    except Exception as e:
        db.rollback()
        return f"Error in batch embedding generation: {str(e)}"
    finally:
        db.close()