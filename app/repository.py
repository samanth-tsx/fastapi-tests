"""
In-memory repository for book persistence.

This module provides:
- In-memory storage using dictionary keyed by UUID
- Helper methods for converting between internal and API models
- CRUD operations for books
"""

import uuid
from datetime import datetime
from typing import Dict, List, Optional

from .exceptions import BookNotFoundError
from .logger import app_logger
from .models import Book, BookCreate, BookUpdate, BookResponse


class BookRepository:
    """In-memory repository for book persistence."""
    
    def __init__(self):
        """Initialize the repository with empty storage."""
        self._books: Dict[uuid.UUID, Book] = {}
        app_logger.info("Book repository initialized")
    
    def create_book(self, book_data: BookCreate) -> Book:
        """
        Create a new book.
        
        Args:
            book_data: Book creation data
            
        Returns:
            Created book instance
        """
        book_id = uuid.uuid4()
        now = datetime.utcnow()
        
        book = Book(
            id=book_id,
            title=book_data.title,
            author=book_data.author,
            published_year=book_data.published_year,
            price=book_data.price,
            tags=book_data.tags or [],
            created_at=now,
            updated_at=now
        )
        
        self._books[book_id] = book
        app_logger.info(f"Created book with ID: {book_id}")
        app_logger.debug(f"Book data: {book_data.dict()}")
        
        return book
    
    def get_book(self, book_id: uuid.UUID) -> Book:
        """
        Retrieve a book by ID.
        
        Args:
            book_id: The book's UUID
            
        Returns:
            Book instance
            
        Raises:
            BookNotFoundError: If book doesn't exist
        """
        if book_id not in self._books:
            app_logger.warning(f"Book not found with ID: {book_id}")
            raise BookNotFoundError(f"Book with ID '{book_id}' not found")
        
        book = self._books[book_id]
        app_logger.debug(f"Retrieved book with ID: {book_id}")
        return book
    
    def update_book(self, book_id: uuid.UUID, book_data: BookUpdate) -> Book:
        """
        Update an existing book.
        
        Args:
            book_id: The book's UUID
            book_data: Book update data
            
        Returns:
            Updated book instance
            
        Raises:
            BookNotFoundError: If book doesn't exist
        """
        if book_id not in self._books:
            app_logger.warning(f"Book not found for update with ID: {book_id}")
            raise BookNotFoundError(f"Book with ID '{book_id}' not found")
        
        book = self._books[book_id]
        
        # Update only provided fields
        update_data = book_data.dict(exclude_unset=True)
        if update_data:
            for field, value in update_data.items():
                setattr(book, field, value)
            book.updated_at = datetime.utcnow()
            
            app_logger.info(f"Updated book with ID: {book_id}")
            app_logger.debug(f"Update data: {update_data}")
        
        return book
    
    def delete_book(self, book_id: uuid.UUID) -> None:
        """
        Delete a book.
        
        Args:
            book_id: The book's UUID
            
        Raises:
            BookNotFoundError: If book doesn't exist
        """
        if book_id not in self._books:
            app_logger.warning(f"Book not found for deletion with ID: {book_id}")
            raise BookNotFoundError(f"Book with ID '{book_id}' not found")
        
        del self._books[book_id]
        app_logger.info(f"Deleted book with ID: {book_id}")
    
    def list_books(self, tag_filter: Optional[str] = None) -> List[Book]:
        """
        List all books, optionally filtered by tag.
        
        Args:
            tag_filter: Optional tag to filter books
            
        Returns:
            List of book instances
        """
        books = list(self._books.values())
        
        if tag_filter:
            books = [book for book in books if tag_filter in book.tags]
            app_logger.debug(f"Filtered books by tag '{tag_filter}': {len(books)} books found")
        else:
            app_logger.debug(f"Retrieved all books: {len(books)} books found")
        
        return books
    
    def clear(self) -> None:
        """Clear all books from the repository (for testing)."""
        self._books.clear()
        app_logger.info("Repository cleared")


def book_to_response(book: Book) -> BookResponse:
    """
    Convert internal Book entity to API response model.
    
    Args:
        book: Internal book entity
        
    Returns:
        API response model
    """
    return BookResponse(
        id=book.id,
        title=book.title,
        author=book.author,
        published_year=book.published_year,
        price=book.price,
        tags=book.tags,
        created_at=book.created_at,
        updated_at=book.updated_at
    )


# Global repository instance
book_repository = BookRepository() 