"""
Data models for the Book Management API.

This module contains:
- Internal business entity (Book) using @pydantic.dataclasses.dataclass
- API request/response models with validation
- Field descriptions for OpenAPI documentation
"""

import uuid
from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field, validator
from pydantic.dataclasses import dataclass


@dataclass
class Book:
    """
    Internal business entity for a Book.
    
    This is the core domain model used for business logic and persistence.
    """
    id: uuid.UUID
    title: str
    author: str
    published_year: int
    price: float
    tags: List[str]
    created_at: datetime
    updated_at: datetime


class BookCreate(BaseModel):
    """Request model for creating a new book."""
    
    title: str = Field(
        ...,
        min_length=1,
        max_length=500,
        description="The title of the book",
        example="Clean Architecture"
    )
    author: str = Field(
        ...,
        min_length=1,
        max_length=200,
        description="The author of the book",
        example="Robert C. Martin"
    )
    published_year: int = Field(
        ...,
        ge=1900,
        le=datetime.now().year,
        description="The year the book was published",
        example=2017
    )
    price: float = Field(
        ...,
        gt=0,
        description="The price of the book in INR",
        example=750.0
    )
    tags: Optional[List[str]] = Field(
        default=[],
        description="Optional tags for categorizing the book",
        example=["architecture", "design"]
    )

    @validator('title', 'author')
    def validate_non_empty_strings(cls, v):
        """Ensure title and author are not empty or whitespace-only."""
        if not v or not v.strip():
            raise ValueError('Field cannot be empty or whitespace-only')
        return v.strip()

    @validator('tags', pre=True)
    def validate_tags(cls, v):
        """Ensure tags are valid strings."""
        if v is None:
            return []
        if not isinstance(v, list):
            raise ValueError('Tags must be a list')
        return [str(tag).strip() for tag in v if tag and str(tag).strip()]


class BookUpdate(BaseModel):
    """Request model for updating an existing book (all fields optional)."""
    
    title: Optional[str] = Field(
        None,
        min_length=1,
        max_length=500,
        description="The title of the book",
        example="Clean Architecture (Updated)"
    )
    author: Optional[str] = Field(
        None,
        min_length=1,
        max_length=200,
        description="The author of the book",
        example="Robert C. Martin"
    )
    published_year: Optional[int] = Field(
        None,
        ge=1900,
        le=datetime.now().year,
        description="The year the book was published",
        example=2017
    )
    price: Optional[float] = Field(
        None,
        gt=0,
        description="The price of the book in INR",
        example=800.0
    )
    tags: Optional[List[str]] = Field(
        None,
        description="Optional tags for categorizing the book",
        example=["architecture", "design", "software"]
    )

    @validator('title', 'author')
    def validate_non_empty_strings(cls, v):
        """Ensure title and author are not empty or whitespace-only."""
        if v is not None:
            if not v or not v.strip():
                raise ValueError('Field cannot be empty or whitespace-only')
            return v.strip()
        return v

    @validator('tags', pre=True)
    def validate_tags(cls, v):
        """Ensure tags are valid strings."""
        if v is None:
            return v
        if not isinstance(v, list):
            raise ValueError('Tags must be a list')
        return [str(tag).strip() for tag in v if tag and str(tag).strip()]


class BookResponse(BaseModel):
    """Response model for book data."""
    
    id: uuid.UUID = Field(
        ...,
        description="Unique identifier for the book",
        example="123e4567-e89b-12d3-a456-426614174000"
    )
    title: str = Field(
        ...,
        description="The title of the book",
        example="Clean Architecture"
    )
    author: str = Field(
        ...,
        description="The author of the book",
        example="Robert C. Martin"
    )
    published_year: int = Field(
        ...,
        description="The year the book was published",
        example=2017
    )
    price: float = Field(
        ...,
        description="The price of the book in INR",
        example=750.0
    )
    tags: List[str] = Field(
        ...,
        description="Tags for categorizing the book",
        example=["architecture", "design"]
    )
    created_at: datetime = Field(
        ...,
        description="Timestamp when the book was created",
        example="2023-01-01T12:00:00"
    )
    updated_at: datetime = Field(
        ...,
        description="Timestamp when the book was last updated",
        example="2023-01-01T12:00:00"
    )

    class Config:
        """Pydantic configuration."""
        from_attributes = True
        json_encoders = {
            uuid.UUID: str,
            datetime: lambda v: v.isoformat()
        }


class ErrorResponse(BaseModel):
    """Standard error response model."""
    
    error: str = Field(
        ...,
        description="Type of error that occurred",
        example="validation_error"
    )
    message: str = Field(
        ...,
        description="Human-readable error message",
        example="Input validation failed"
    )
    details: Optional[dict] = Field(
        None,
        description="Additional error details if available",
        example={"errors": [{"field": "title", "message": "Field cannot be empty"}]}
    ) 