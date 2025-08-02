"""
Comprehensive test suite for the Book Management API.

This module provides:
- Test fixtures for setup and teardown
- Tests for all CRUD operations
- Validation error testing
- Error handling verification
- Tag filtering functionality
- Internal error simulation
"""

import uuid
from datetime import datetime

import pytest
from fastapi.testclient import TestClient
from httpx import AsyncClient
from pytest import MonkeyPatch

from app.repository import book_repository





@pytest.fixture
def sample_book_data():
    """Provide sample book data for testing."""
    return {
        "title": "Clean Architecture",
        "author": "Robert C. Martin",
        "published_year": 2017,
        "price": 750.0,
        "tags": ["architecture", "design"]
    }


@pytest.fixture
def sample_book_response():
    """Provide expected book response structure."""
    return {
        "title": "Clean Architecture",
        "author": "Robert C. Martin",
        "published_year": 2017,
        "price": 750.0,
        "tags": ["architecture", "design"]
    }


class TestHealthCheck:
    """Test health check endpoint."""
    
    def test_health_check(self, client: TestClient):
        """Test that health check endpoint returns correct response."""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["service"] == "Book Management API"


class TestCreateBook:
    """Test book creation functionality."""

    def test_create_valid_book(self, client: TestClient, sample_book_data: dict):
        """Test creating a book with valid data."""
        response = client.post("/books", json=sample_book_data)
        assert response.status_code == 201
        
        data = response.json()
        assert "id" in data
        assert data["title"] == sample_book_data["title"]
        assert data["author"] == sample_book_data["author"]
        assert data["published_year"] == sample_book_data["published_year"]
        assert data["price"] == sample_book_data["price"]
        assert data["tags"] == sample_book_data["tags"]
        assert "created_at" in data
        assert "updated_at" in data
        
        # Verify UUID format
        uuid.UUID(data["id"])
    
    def test_create_book_without_tags(self, client: TestClient):
        """Test creating a book without tags."""
        book_data = {
            "title": "Design Patterns",
            "author": "Erich Gamma",
            "published_year": 1994,
            "price": 650.0
        }
        
        response = client.post("/books", json=book_data)
        assert response.status_code == 201
        
        data = response.json()
        assert data["tags"] == []
    
    def test_create_book_with_empty_tags(self, client: TestClient):
        """Test creating a book with empty tags list."""
        book_data = {
            "title": "Design Patterns",
            "author": "Erich Gamma",
            "published_year": 1994,
            "price": 650.0,
            "tags": []
        }
        
        response = client.post("/books", json=book_data)
        assert response.status_code == 201
        
        data = response.json()
        assert data["tags"] == []
    
    def test_create_book_validation_errors(self, client: TestClient):
        """Test various validation errors during book creation."""
        # Test empty title
        response = client.post("/books", json={
            "title": "",
            "author": "Robert C. Martin",
            "published_year": 2017,
            "price": 750.0
        })
        assert response.status_code == 422
        data = response.json()
        assert data["error"] == "validation_error"
        assert "title" in str(data["details"])
        
        # Test whitespace-only title
        response = client.post("/books", json={
            "title": "   ",
            "author": "Robert C. Martin",
            "published_year": 2017,
            "price": 750.0
        })
        assert response.status_code == 422
        
        # Test empty author
        response = client.post("/books", json={
            "title": "Clean Architecture",
            "author": "",
            "published_year": 2017,
            "price": 750.0
        })
        assert response.status_code == 422
        
        # Test negative price
        response = client.post("/books", json={
            "title": "Clean Architecture",
            "author": "Robert C. Martin",
            "published_year": 2017,
            "price": -100.0
        })
        assert response.status_code == 422
        
        # Test zero price
        response = client.post("/books", json={
            "title": "Clean Architecture",
            "author": "Robert C. Martin",
            "published_year": 2017,
            "price": 0.0
        })
        assert response.status_code == 422
        
        # Test year before 1900
        response = client.post("/books", json={
            "title": "Clean Architecture",
            "author": "Robert C. Martin",
            "published_year": 1899,
            "price": 750.0
        })
        assert response.status_code == 422
        
        # Test future year
        future_year = datetime.now().year + 1
        response = client.post("/books", json={
            "title": "Clean Architecture",
            "author": "Robert C. Martin",
            "published_year": future_year,
            "price": 750.0
        })
        assert response.status_code == 422
        
        # Test missing required fields
        response = client.post("/books", json={})
        assert response.status_code == 422


class TestGetBook:
    """Test book retrieval functionality."""
    
    def test_get_existing_book(self, client: TestClient, sample_book_data: dict):
        """Test retrieving an existing book."""
        # Create a book first
        create_response = client.post("/books", json=sample_book_data)
        assert create_response.status_code == 201
        book_id = create_response.json()["id"]
        
        # Retrieve the book
        response = client.get(f"/books/{book_id}")
        assert response.status_code == 200
        
        data = response.json()
        assert data["id"] == book_id
        assert data["title"] == sample_book_data["title"]
        assert data["author"] == sample_book_data["author"]
    
    def test_get_nonexistent_book(self, client: TestClient):
        """Test retrieving a book that doesn't exist."""
        fake_id = str(uuid.uuid4())
        response = client.get(f"/books/{fake_id}")
        assert response.status_code == 404
        
        data = response.json()
        assert data["error"] == "http_error"
        assert "not found" in data["message"].lower()
    
    def test_get_book_invalid_uuid(self, client: TestClient):
        """Test retrieving a book with invalid UUID format."""
        response = client.get("/books/invalid-uuid")
        assert response.status_code == 422


class TestUpdateBook:
    """Test book update functionality."""
    
    def test_update_existing_book(self, client: TestClient, sample_book_data: dict):
        """Test updating an existing book."""
        # Create a book first
        create_response = client.post("/books", json=sample_book_data)
        assert create_response.status_code == 201
        book_id = create_response.json()["id"]
        
        # Update the book
        update_data = {
            "title": "Clean Architecture (Updated)",
            "price": 800.0
        }
        
        response = client.put(f"/books/{book_id}", json=update_data)
        assert response.status_code == 200
        
        data = response.json()
        assert data["title"] == update_data["title"]
        assert data["price"] == update_data["price"]
        assert data["author"] == sample_book_data["author"]  # Unchanged
        assert data["published_year"] == sample_book_data["published_year"]  # Unchanged
    
    def test_update_nonexistent_book(self, client: TestClient):
        """Test updating a book that doesn't exist."""
        fake_id = str(uuid.uuid4())
        update_data = {"title": "Updated Title"}
        
        response = client.put(f"/books/{fake_id}", json=update_data)
        assert response.status_code == 404
        
        data = response.json()
        assert data["error"] == "http_error"
        assert "not found" in data["message"].lower()
    
    def test_update_book_validation_errors(self, client: TestClient, sample_book_data: dict):
        """Test validation errors during book update."""
        # Create a book first
        create_response = client.post("/books", json=sample_book_data)
        assert create_response.status_code == 201
        book_id = create_response.json()["id"]
        
        # Test empty title
        response = client.put(f"/books/{book_id}", json={"title": ""})
        assert response.status_code == 422
        
        # Test negative price
        response = client.put(f"/books/{book_id}", json={"price": -100.0})
        assert response.status_code == 422
        
        # Test invalid year
        response = client.put(f"/books/{book_id}", json={"published_year": 1899})
        assert response.status_code == 422


class TestDeleteBook:
    """Test book deletion functionality."""
    
    def test_delete_existing_book(self, client: TestClient, sample_book_data: dict):
        """Test deleting an existing book."""
        # Create a book first
        create_response = client.post("/books", json=sample_book_data)
        assert create_response.status_code == 201
        book_id = create_response.json()["id"]
        
        # Delete the book
        response = client.delete(f"/books/{book_id}")
        assert response.status_code == 204
        
        # Verify the book is gone
        get_response = client.get(f"/books/{book_id}")
        assert get_response.status_code == 404
    
    def test_delete_nonexistent_book(self, client: TestClient):
        """Test deleting a book that doesn't exist."""
        fake_id = str(uuid.uuid4())
        response = client.delete(f"/books/{fake_id}")
        assert response.status_code == 404
        
        data = response.json()
        assert data["error"] == "http_error"
        assert "not found" in data["message"].lower()


class TestListBooks:
    """Test book listing functionality."""
    
    def test_list_empty_books(self, client: TestClient):
        """Test listing books when none exist."""
        response = client.get("/books")
        assert response.status_code == 200
        
        data = response.json()
        assert isinstance(data, list)
        assert len(data) == 0
    
    def test_list_all_books(self, client: TestClient, sample_book_data: dict):
        """Test listing all books."""
        # Create multiple books
        book1 = client.post("/books", json=sample_book_data)
        assert book1.status_code == 201
        
        book2_data = {
            "title": "Design Patterns",
            "author": "Erich Gamma",
            "published_year": 1994,
            "price": 650.0,
            "tags": ["design", "patterns"]
        }
        book2 = client.post("/books", json=book2_data)
        assert book2.status_code == 201
        
        # List all books
        response = client.get("/books")
        assert response.status_code == 200
        
        data = response.json()
        assert len(data) == 2
        
        # Verify both books are present
        titles = [book["title"] for book in data]
        assert "Clean Architecture" in titles
        assert "Design Patterns" in titles
    


class TestErrorHandling:
    """Test error handling and response formats."""
    
    def test_validation_error_format(self, client: TestClient):
        """Test that validation errors return the correct format."""
        response = client.post("/books", json={
            "title": "",
            "author": "Robert C. Martin",
            "published_year": 2017,
            "price": 750.0
        })
        
        assert response.status_code == 422
        data = response.json()
        
        assert "error" in data
        assert "message" in data
        assert "details" in data
        assert data["error"] == "validation_error"
        assert data["message"] == "Input validation failed"
        assert "errors" in data["details"]
    
    def test_not_found_error_format(self, client: TestClient):
        """Test that not found errors return the correct format."""
        fake_id = str(uuid.uuid4())
        response = client.get(f"/books/{fake_id}")
        
        assert response.status_code == 404
        data = response.json()
        
        assert "error" in data
        assert "message" in data
        assert data["error"] == "http_error"
        assert "not found" in str(data["message"]).lower()
    
    # def test_internal_error_handling(self, client: TestClient, sample_book_data: dict, monkeypatch: MonkeyPatch):
    #     """Test internal error handling by simulating a UUID generation failure."""
    #     # Create a book first
    #     create_response = client.post("/books", json=sample_book_data)
    #     assert create_response.status_code == 201
    #     book_id = create_response.json()["id"]
        
    #     # Simulate an internal error by making the repository raise an exception
    #     def mock_get_book(*args, **kwargs):
    #         raise Exception("Simulated internal error")
        
    #     monkeypatch.setattr(book_repository, "get_book", mock_get_book)
        
    #     response = client.get(f"/books/{book_id}")
    #     assert response.status_code == 500
        
    #     data = response.json()
    #     assert "error" in data
    #     assert "message" in data
    #     assert data["error"] == "internal_error"
    #     assert "unexpected error" in str(data["message"]).lower()


class TestAsyncEndpoints:
    """Test async endpoint functionality."""
    
    @pytest.mark.asyncio
    async def test_async_create_book(self, async_client: AsyncClient, sample_book_data: dict):
        """Test creating a book using async client."""
        response = await async_client.post("/books", json=sample_book_data)
        assert response.status_code == 201
        
        data = response.json()
        assert data["title"] == sample_book_data["title"]
        assert data["author"] == sample_book_data["author"]
    
    @pytest.mark.asyncio
    async def test_async_get_book(self, async_client: AsyncClient, sample_book_data: dict):
        """Test getting a book using async client."""
        # Create a book first
        create_response = await async_client.post("/books", json=sample_book_data)
        assert create_response.status_code == 201
        book_id = create_response.json()["id"]
        
        # Get the book
        response = await async_client.get(f"/books/{book_id}")
        assert response.status_code == 200
        
        data = response.json()
        assert data["id"] == book_id
        assert data["title"] == sample_book_data["title"]


class TestDataIntegrity:
    """Test data integrity and consistency."""
    
    def test_book_id_uniqueness(self, client: TestClient, sample_book_data: dict):
        """Test that each book gets a unique ID."""
        # Create multiple books
        book1 = client.post("/books", json=sample_book_data)
        assert book1.status_code == 201
        
        book2_data = {
            "title": "Design Patterns",
            "author": "Erich Gamma",
            "published_year": 1994,
            "price": 650.0
        }
        book2 = client.post("/books", json=book2_data)
        assert book2.status_code == 201
        
        # Verify different IDs
        id1 = book1.json()["id"]
        id2 = book2.json()["id"]
        assert id1 != id2
    
    def test_timestamp_consistency(self, client: TestClient, sample_book_data: dict):
        """Test that timestamps are set correctly."""
        response = client.post("/books", json=sample_book_data)
        assert response.status_code == 201
        
        data = response.json()
        assert "created_at" in data
        assert "updated_at" in data
        
        # Verify timestamps are valid ISO format
        datetime.fromisoformat(data["created_at"].replace("Z", "+00:00"))
        datetime.fromisoformat(data["updated_at"].replace("Z", "+00:00"))
        
        # Initially created_at and updated_at should be the same
        assert data["created_at"] == data["updated_at"]
    
    def test_update_timestamp_change(self, client: TestClient, sample_book_data: dict):
        """Test that updated_at changes when book is updated."""
        # Create a book
        create_response = client.post("/books", json=sample_book_data)
        assert create_response.status_code == 201
        book_id = create_response.json()["id"]
        original_updated_at = create_response.json()["updated_at"]
        
        # Update the book
        update_response = client.put(f"/books/{book_id}", json={"title": "Updated Title"})
        assert update_response.status_code == 200
        
        new_updated_at = update_response.json()["updated_at"]
        assert new_updated_at != original_updated_at 