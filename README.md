# Book Management API

A production-ready FastAPI service for managing books with comprehensive CRUD operations, validation, error handling, and testing.

## Features

- **Full CRUD Operations**: Create, Read, Update, Delete books
- **Data Validation**: Strict validation with Pydantic models
- **Rich Documentation**: Auto-generated OpenAPI/Swagger documentation
- **Structured Logging**: Centralized logging with file rotation
- **Error Handling**: Comprehensive error handling with standardized responses
- **Tag Filtering**: Filter books by tags
- **Comprehensive Testing**: Full test coverage with pytest
- **Type Safety**: Full type hints throughout the codebase

## Architecture

The application follows a clean architecture pattern with clear separation of concerns:

```
app/
├── __init__.py          # Package initialization
├── main.py             # FastAPI application and endpoints
├── models.py           # Pydantic data models
├── repository.py       # In-memory data persistence
├── exceptions.py       # Custom exceptions and error handling
└── logger.py          # Logging configuration

tests/
└── test_books.py      # Comprehensive test suite
```

## Setup Instructions

### Prerequisites

- Python 3.8 or higher
- pip (Python package installer)

### Installation

1. **Clone the repository** (if applicable):
   ```bash
   git clone <repository-url>
   cd assignment
   ```

2. **Create a virtual environment**:
   ```bash
   python -m venv venv
   
   # On Windows
   venv\Scripts\activate
   
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

### Running the Server

Start the development server:

```bash
# Using uvicorn directly
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Or using the built-in runner
python -m app.main
```

The API will be available at:
- **API**: http://localhost:8000
- **Interactive Documentation (Swagger UI)**: http://localhost:8000/docs
- **Alternative Documentation (ReDoc)**: http://localhost:8000/redoc
- **OpenAPI Schema**: http://localhost:8000/openapi.json

### Running Tests

Run the complete test suite:

```bash
# Run all tests
pytest

# Run with verbose output
pytest -v

# Run with coverage report
pytest --cov=app

# Run specific test file
pytest tests/test_books.py

# Run specific test class
pytest tests/test_books.py::TestCreateBook

# Run specific test method
pytest tests/test_books.py::TestCreateBook::test_create_valid_book
```

## API Endpoints

### Health Check
- **GET** `/health` - Check API health status

### Books

#### Create Book
- **POST** `/books` - Create a new book
- **Status**: 201 Created
- **Request Body**: Book creation data
- **Response**: Created book with ID and timestamps

#### Get Book
- **GET** `/books/{book_id}` - Retrieve a book by ID
- **Status**: 200 OK
- **Response**: Book information

#### Update Book
- **PUT** `/books/{book_id}` - Update an existing book
- **Status**: 200 OK
- **Request Body**: Partial book update data
- **Response**: Updated book information

#### Delete Book
- **DELETE** `/books/{book_id}` - Delete a book
- **Status**: 204 No Content

#### List Books
- **GET** `/books` - List all books
- **Query Parameters**: `tag` (optional) - Filter by tag
- **Status**: 200 OK
- **Response**: List of books

## Data Models

### Book Entity (Internal)
```python
@dataclass
class Book:
    id: uuid.UUID
    title: str
    author: str
    published_year: int
    price: float
    tags: List[str]
    created_at: datetime
    updated_at: datetime
```

### API Models

#### BookCreate (Request)
```json
{
  "title": "Clean Architecture",
  "author": "Robert C. Martin",
  "published_year": 2017,
  "price": 750.0,
  "tags": ["architecture", "design"]
}
```

#### BookResponse (Response)
```json
{
  "id": "123e4567-e89b-12d3-a456-426614174000",
  "title": "Clean Architecture",
  "author": "Robert C. Martin",
  "published_year": 2017,
  "price": 750.0,
  "tags": ["architecture", "design"],
  "created_at": "2023-01-01T12:00:00",
  "updated_at": "2023-01-01T12:00:00"
}
```

## Validation Rules

- **title**: Non-empty string, max 500 characters
- **author**: Non-empty string, max 200 characters
- **published_year**: Integer between 1900 and current year
- **price**: Positive float (INR)
- **tags**: Optional list of strings

## Usage Examples

### Using curl

#### Create a Book
```bash
curl -X POST http://localhost:8000/books \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Clean Architecture",
    "author": "Robert C. Martin",
    "published_year": 2017,
    "price": 750.0,
    "tags": ["architecture", "design"]
  }'
```

#### Get a Book
```bash
curl http://localhost:8000/books/123e4567-e89b-12d3-a456-426614174000
```

#### Update a Book
```bash
curl -X PUT http://localhost:8000/books/123e4567-e89b-12d3-a456-426614174000 \
  -H "Content-Type: application/json" \
  -d '{"title": "Clean Architecture (Updated)"}'
```

#### Delete a Book
```bash
curl -X DELETE http://localhost:8000/books/123e4567-e89b-12d3-a456-426614174000
```

#### List All Books
```bash
curl http://localhost:8000/books
```

#### Filter Books by Tag
```bash
curl http://localhost:8000/books?tag=design
```

### Using Python requests

```python
import requests

# Base URL
base_url = "http://localhost:8000"

# Create a book
book_data = {
    "title": "Clean Architecture",
    "author": "Robert C. Martin",
    "published_year": 2017,
    "price": 750.0,
    "tags": ["architecture", "design"]
}

response = requests.post(f"{base_url}/books", json=book_data)
book = response.json()
book_id = book["id"]

# Get the book
response = requests.get(f"{base_url}/books/{book_id}")
book = response.json()

# Update the book
update_data = {"price": 800.0}
response = requests.put(f"{base_url}/books/{book_id}", json=update_data)

# List books with tag filter
response = requests.get(f"{base_url}/books", params={"tag": "design"})
books = response.json()

# Delete the book
response = requests.delete(f"{base_url}/books/{book_id}")
```

## Error Handling

The API provides standardized error responses:

### Validation Error (422)
```json
{
  "error": "validation_error",
  "message": "Input validation failed",
  "details": {
    "errors": [
      {
        "field": "title",
        "message": "Field cannot be empty or whitespace-only",
        "type": "value_error"
      }
    ]
  }
}
```

### Not Found Error (404)
```json
{
  "error": "http_error",
  "message": "Book with ID '123e4567-e89b-12d3-a456-426614174000' not found"
}
```

### Internal Error (500)
```json
{
  "error": "internal_error",
  "message": "An unexpected error occurred. Please try again later."
}
```

## Logging

The application uses structured logging with the following configuration:

- **Log File**: `logs/app.log`
- **Rotation**: 10MB max file size, 5 backup files
- **Levels**:
  - **DEBUG**: Request/response data, internal state changes
  - **INFO**: Successful operations
  - **WARNING**: Expected problems (validation, not found)
  - **ERROR**: Unexpected exceptions with stack traces

### Log Format
```
2023-01-01 12:00:00 - book_api - INFO - Created book with ID: 123e4567-e89b-12d3-a456-426614174000
```

### Viewing Logs
```bash
# View recent logs
tail -f logs/app.log

# Search for specific operations
grep "Created book" logs/app.log

# View error logs
grep "ERROR" logs/app.log
```

## Testing

The test suite covers:

- ✅ All CRUD operations
- ✅ Data validation
- ✅ Error handling
- ✅ Tag filtering
- ✅ Edge cases
- ✅ Async endpoints
- ✅ Data integrity

### Test Structure
- **TestCreateBook**: Book creation and validation
- **TestGetBook**: Book retrieval
- **TestUpdateBook**: Book updates
- **TestDeleteBook**: Book deletion
- **TestListBooks**: Book listing and filtering
- **TestErrorHandling**: Error response formats
- **TestAsyncEndpoints**: Async functionality
- **TestDataIntegrity**: Data consistency

### Running Specific Tests
```bash
# Test only creation
pytest tests/test_books.py::TestCreateBook

# Test only validation errors
pytest tests/test_books.py::TestCreateBook::test_create_book_validation_errors

# Test with coverage
pytest --cov=app --cov-report=html
```

## Development

### Project Structure
```
assignment/
├── app/                    # Application code
│   ├── __init__.py
│   ├── main.py            # FastAPI app and endpoints
│   ├── models.py          # Data models
│   ├── repository.py      # Data persistence
│   ├── exceptions.py      # Error handling
│   └── logger.py          # Logging setup
├── tests/                 # Test suite
│   ├── __init__.py
│   └── test_books.py      # Comprehensive tests
├── logs/                  # Log files (created at runtime)
├── requirements.txt       # Dependencies
└── README.md             # This file
```

### Key Design Decisions

1. **Separation of Concerns**: Clear separation between API models, internal entities, and persistence
2. **Type Safety**: Full type hints for better IDE support and runtime safety
3. **Error Handling**: Centralized error handling with consistent response formats
4. **Logging**: Structured logging with appropriate levels for different types of events
5. **Testing**: Comprehensive test coverage with isolated test fixtures
6. **Documentation**: Rich OpenAPI documentation with examples

### Extending the Application

To add new features:

1. **New Endpoints**: Add to `app/main.py`
2. **New Models**: Add to `app/models.py`
3. **New Business Logic**: Add to `app/repository.py`
4. **New Tests**: Add to `tests/test_books.py`

## Production Considerations

For production deployment:

1. **Database**: Replace in-memory storage with a proper database
2. **Authentication**: Add authentication and authorization
3. **Rate Limiting**: Implement rate limiting
4. **Caching**: Add caching for frequently accessed data
5. **Monitoring**: Add health checks and metrics
6. **Security**: Add input sanitization and security headers
7. **Environment Variables**: Use environment variables for configuration

## Troubleshooting

### Common Issues

1. **Port already in use**: Change the port in the uvicorn command
2. **Import errors**: Ensure you're in the correct directory and virtual environment is activated
3. **Test failures**: Clear the repository between tests (handled automatically by fixtures)

### Debug Mode

Enable debug logging:
```python
# In app/logger.py, change the console handler level
console_handler.setLevel(logging.DEBUG)
```

## License

This project is licensed under the MIT License.

## Support

For questions or issues, please refer to the API documentation at `/docs` or `/redoc` when the server is running. 