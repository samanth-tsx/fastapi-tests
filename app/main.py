"""
Main FastAPI application for the Book Management API.

This module provides:
- FastAPI application setup with OpenAPI documentation
- All CRUD endpoints for book management
- Global error handling middleware
- Request/response logging
"""

import uuid
from typing import List

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import ValidationError

from .exceptions import BookNotFoundError, handle_book_not_found, handle_internal_error, handle_validation_error
from .logger import app_logger
from .models import BookCreate, BookResponse, BookUpdate, ErrorResponse
from .repository import book_repository, book_to_response

# Create FastAPI application
app = FastAPI(
    title="Book Management API",
    description="""
    A comprehensive API for managing books with full CRUD operations.
    
    ## Features
    
    * **Create books** - Add new books with validation
    * **Read books** - Retrieve books by ID or list all with optional filtering
    * **Update books** - Modify existing books with partial updates
    * **Delete books** - Remove books from the system
    * **Filter by tags** - Find books containing specific tags
    
    ## Data Validation
    
    * Title and author must be non-empty strings
    * Published year must be between 1900 and current year
    * Price must be a positive number
    * Tags are optional and must be valid strings
    """,
    version="1.0.0",
    contact={
        "name": "Book API Support",
        "email": "support@bookapi.com",
    },
    license_info={
        "name": "MIT",
        "url": "https://opensource.org/licenses/MIT",
    },
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)


# Global exception handlers
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handle Pydantic validation errors."""
    error_response = handle_validation_error(exc)
    app_logger.warning(f"Validation error: {error_response}")
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=error_response
    )


@app.exception_handler(BookNotFoundError)
async def book_not_found_handler(request: Request, exc: BookNotFoundError):
    """Handle book not found errors."""
    error_response = {
        "error": "http_error",
        "message": str(exc)
    }
    app_logger.warning(f"Book not found: {str(exc)}")
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content=error_response
    )


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Handle all other unexpected errors."""
    error_response = handle_internal_error(exc)
    app_logger.error(f"Unexpected error: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=error_response
    )


# Middleware for request/response logging
@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log incoming requests and responses."""
    app_logger.debug(f"Incoming request: {request.method} {request.url}")
    
    response = await call_next(request)
    
    app_logger.debug(f"Response status: {response.status_code}")
    return response


# Health check endpoint
@app.get("/health", tags=["Health"])
async def health_check():
    """
    Health check endpoint.
    
    Returns a simple status to verify the API is running.
    """
    return {"status": "healthy", "service": "Book Management API"}


# Book endpoints
@app.post(
    "/books",
    response_model=BookResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Books"],
    summary="Create a new book",
    description="""
    Create a new book with the provided information.
    
    The book will be assigned a unique UUID and timestamps will be set automatically.
    All fields are validated according to the business rules.
    """
)
async def create_book(book_data: BookCreate) -> BookResponse:
    """
    Create a new book.
    
    Args:
        book_data: Book creation data with validation
        
    Returns:
        Created book with generated ID and timestamps
        
    Raises:
        HTTPException: 422 if validation fails
    """
    book = book_repository.create_book(book_data)
    return book_to_response(book)


@app.get(
    "/books/{book_id}",
    response_model=BookResponse,
    tags=["Books"],
    summary="Get a book by ID",
    description="""
    Retrieve a book by its unique UUID.
    
    Returns the complete book information including metadata.
    """,   
)
async def get_book(book_id: uuid.UUID) -> BookResponse:
    """
    Get a book by its ID.
    
    Args:
        book_id: The book's UUID
        
    Returns:
        Book information
        
    Raises:
        HTTPException: 404 if book not found
    """
    book = book_repository.get_book(book_id)
    return book_to_response(book)


@app.put(
    "/books/{book_id}",
    response_model=BookResponse,
    tags=["Books"],
    summary="Update a book",
    description="""
    Update an existing book with partial or complete data.
    
    Only the provided fields will be updated. The updated_at timestamp
    will be automatically set to the current time.
    """,
    responses={
        200: {
            "description": "Book updated successfully",
            "content": {
                "application/json": {
                    "example": {
                        "id": "123e4567-e89b-12d3-a456-426614174000",
                        "title": "Clean Architecture (Updated)",
                        "author": "Robert C. Martin",
                        "published_year": 2017,
                        "price": 800.0,
                        "tags": ["architecture", "design", "software"],
                        "created_at": "2023-01-01T12:00:00",
                        "updated_at": "2023-01-02T14:30:00"
                    }
                }
            }
        },
        404: {
            "description": "Book not found",
            "model": ErrorResponse
        },
        422: {
            "description": "Validation error",
            "model": ErrorResponse
        }
    }
)
async def update_book(book_id: uuid.UUID, book_data: BookUpdate) -> BookResponse:
    """
    Update a book.
    
    Args:
        book_id: The book's UUID
        book_data: Book update data (all fields optional)
        
    Returns:
        Updated book information
        
    Raises:
        HTTPException: 404 if book not found, 422 if validation fails
    """
    book = book_repository.update_book(book_id, book_data)
    return book_to_response(book)


@app.delete(
    "/books/{book_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Books"],
    summary="Delete a book",
    description="""
    Delete a book by its ID.
    
    The book will be permanently removed from the system.
    No content is returned on successful deletion.
    """,
    responses={
        204: {
            "description": "Book deleted successfully"
        },
        404: {
            "description": "Book not found",
            "model": ErrorResponse
        }
    }
)
async def delete_book(book_id: uuid.UUID):
    """
    Delete a book.
    
    Args:
        book_id: The book's UUID
        
    Raises:
        HTTPException: 404 if book not found
    """
    book_repository.delete_book(book_id)


@app.get(
    "/books",
    response_model=List[BookResponse],
    tags=["Books"],
    summary="List all books",
    description="""
    Retrieve all books in the system.
    
    Optionally filter books by tag using the query parameter.
    Returns an empty list if no books match the criteria.
    """,
    responses={
        200: {
            "description": "List of books",
            "content": {
                "application/json": {
                    "example": [
                        {
                            "id": "123e4567-e89b-12d3-a456-426614174000",
                            "title": "Clean Architecture",
                            "author": "Robert C. Martin",
                            "published_year": 2017,
                            "price": 750.0,
                            "tags": ["architecture", "design"],
                            "created_at": "2023-01-01T12:00:00",
                            "updated_at": "2023-01-01T12:00:00"
                        },
                        {
                            "id": "456e7890-e89b-12d3-a456-426614174001",
                            "title": "Design Patterns",
                            "author": "Erich Gamma",
                            "published_year": 1994,
                            "price": 650.0,
                            "tags": ["design", "patterns"],
                            "created_at": "2023-01-02T10:00:00",
                            "updated_at": "2023-01-02T10:00:00"
                        }
                    ]
                }
            }
        }
    }
)
async def list_books(tag: str = None) -> List[BookResponse]:
    """
    List all books, optionally filtered by tag.
    
    Args:
        tag: Optional tag to filter books
        
    Returns:
        List of books matching the criteria
    """
    books = book_repository.list_books(tag_filter=tag)
    return [book_to_response(book) for book in books]


# Startup event
@app.on_event("startup")
async def startup_event():
    """Initialize the application on startup."""
    app_logger.info("Book Management API starting up")


# Shutdown event
@app.on_event("shutdown")
async def shutdown_event():
    """Clean up resources on shutdown."""
    app_logger.info("Book Management API shutting down")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000) 