import requests
import json
import time
import logging

BASE_URL = "http://localhost:8000"

def test_health():
    """Test health endpoint"""
    response = requests.get(f"{BASE_URL}/health")
    assert response.status_code == 200
    logging.info("Health check passed")

def test_create_document():
    """Test document creation"""
    data = {
        "title": "Test Document",
        "content": "This is a test document about machine learning and artificial intelligence.",
        "user_id": "test_user_123"
    }
    
    response = requests.post(f"{BASE_URL}/api/v1/documents", data=data)
    assert response.status_code == 200
    result = response.json()
    logging.info(f"Document created: {result['id']}")
    return result['id']

def test_search(query="machine learning"):
    """Test document search"""
    # Wait a bit for embedding generation
    time.sleep(5)
    
    data = {
        "query": query,
        "user_id": "test_user_123"
    }
    
    response = requests.post(f"{BASE_URL}/api/v1/documents/search", json=data)
    assert response.status_code == 200
    result = response.json()
    logging.info(f"Search completed: found {result['total_results']} results")
    
    for i, doc in enumerate(result['results']):
        logging.info(f"  {i+1}. {doc['title']} (similarity: {doc['similarity_score']:.3f})")

def main():
    """Run all tests"""
    logging.info("🧪 Testing Document Search API")
    logging.info("=" * 40)
    
    try:
        test_health()
        doc_id = test_create_document()
        test_search()
        logging.info("All tests passed!")
        
    except requests.exceptions.ConnectionError:
        logging.error("Could not connect to API. Make sure docker-compose is running.")
    except AssertionError as e:
        logging.error(f"Test failed: {e}")
    except Exception as e:
        logging.error(f"Unexpected error: {e}")

if __name__ == "__main__":
    main()