"""
Custom exceptions and error handling for the Book Management API.

This module provides:
- Custom domain exceptions
- Error response construction utilities
- Centralized error handling logic
"""

from typing import Any, Dict, List, Optional

from fastapi import HTTPException, status
from pydantic import ValidationError


class BookNotFoundError(Exception):
    """
    Raised when a book with the given ID is not found.

    This class is intentionally left empty (using 'pass') because it only serves
    as a custom exception type. In Python, you can define a new exception by
    subclassing Exception, even if you don't add any new methods or properties.

    When you 'raise BookNotFoundError("...")', Python creates an instance of this
    class and raises it as an exception. The presence of the class itself is
    enough for 'raise' to work, because all exceptions in Python are objects
    derived from Exception. The 'pass' simply means there is no additional logic
    or data attached to this exception beyond its type and optional message.
    """
    pass


class BookValidationError(Exception):
    """Raised when book data validation fails."""
    pass


class BookDomainError(Exception):
    """Raised when a domain rule is violated."""
    pass


def create_error_response(
    error_type: str,
    message: str,
    details: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    Create a standardized error response.
    
    Args:
        error_type: Type of error (validation_error, http_error, internal_error)
        message: Human-readable error message
        details: Optional additional error details
        
    Returns:
        Standardized error response dictionary
    """
    response = {
        "error": error_type,
        "message": message
    }
    
    if details:
        response["details"] = details
        
    return response


def handle_validation_error(exc: ValidationError) -> Dict[str, Any]:
    """
    Handle Pydantic validation errors and return structured response.
    
    Args:
        exc: Pydantic ValidationError instance
        
    Returns:
        Structured validation error response
    """
    errors = []
    for error in exc.errors():
        errors.append({
            "field": " -> ".join(str(loc) for loc in error["loc"]),
            "message": error["msg"],
            "type": error["type"]
        })
    
    return create_error_response(
        error_type="validation_error",
        message="Input validation failed",
        details={"errors": errors}
    )


def handle_book_not_found(book_id: str) -> HTTPException:
    """
    Create HTTPException for book not found scenario.
    
    Args:
        book_id: The ID of the book that was not found
        
    Returns:
        HTTPException with 404 status
    """
    return HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=create_error_response(
            error_type="http_error",
            message=f"Book with ID '{book_id}' not found"
        )
    )


def handle_internal_error(exc: Exception) -> Dict[str, Any]:
    """
    Handle unexpected internal errors.
    
    Args:
        exc: The exception that occurred
        
    Returns:
        Structured internal error response
    """
    return create_error_response(
        error_type="internal_error",
        message="An unexpected error occurred. Please try again later."
    ) 