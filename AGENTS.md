# PromQL-Translator Agent Guidelines

## Project Overview

A natural language to Prometheus Query Language (PromQL) translator built with FastAPI and DashScope (Alibaba Cloud). The service translates human-readable alert descriptions into valid PromQL expressions.

## Build & Test Commands

```bash
# Install in development mode
pip install -e .

# Run all tests
pytest

# Run a specific test file
pytest tests/test_translator.py

# Run a specific test function
pytest tests/test_translator.py::test_translator_init

# Run with verbose output
pytest -v

# Run with coverage
pytest --cov=app --cov-report=term-missing
```

## Code Style Guidelines

### General
- Python 3.10+ required
- Follow PEP 8 style guidelines
- Use type hints extensively
- Docstrings required for all public functions and classes (Google style)

### Imports
- Standard library imports first (os, logging, typing)
- Third-party imports second (fastapi, pydantic, openai)
- Local imports last (from app.models import ...)
- Use absolute imports preferred over relative

### Naming Conventions
- Classes: `PascalCase` (e.g., `AlertRuleTranslator`, `TranslationRequest`)
- Functions/variables: `snake_case` (e.g., `translate_alert`, `api_key`)
- Constants: `UPPER_SNAKE_CASE` (e.g., `MAX_RETRIES`)
- Files/modules: `snake_case` (e.g., `translator.py`, `models.py`)

### Types & Pydantic
- Use `typing.Optional[T]` for optional fields
- Use `pydantic.BaseModel` for all request/response models
- Field descriptions required for all model fields using `Field(...)`
- Prefer `str | None` over `Optional[str]` for Python 3.10+

### Error Handling
- Catch specific exceptions, don't use bare `except`
- Log errors with `logger.error(..., exc_info=True) for debugging
- Return user-friendly error messages to API clients
- Never expose sensitive data in error messages

### Logging
- Use `logging.getLogger(__name__)` for module-specific loggers
- Set appropriate log levels (INFO for normal operations, WARNING for recoverable issues, ERROR for failures)
- Include context in log messages (e.g., "Processing translation request for metric: {metric_name}")

### asyncio
- Use `pytest-asyncio` with `asyncio_mode = auto`
- Set `asyncio_default_fixture_loop_scope = function` for test isolation
- Mark async test functions with `@pytest.mark.asyncio`
- Use `await` for async operations in tests

### Configuration
- Environment variables for configuration (`.env` file, see `.env.example`)
- Use `python-dotenv` for local development
- Default values should be provided for all optional environment variables

### Formatting
- Use 4-space indentation
- Line length ≤ 120 characters
- Prefer双引号 over 单引号 for strings (consistent with Python ecosystem)
- Add blank lines between top-level function/class definitions

## Project Structure

```
PromQL-Translator/
├── app/                    # Application code
│   ├── __init__.py
│   ├── main.py            # FastAPI application and endpoints
│   ├── models.py          # Pydantic data models
│   └── translator.py      # Core translation logic
├── config/                # Configuration files
│   └── few_shot_examples.yaml  # Few-shot examples for AI prompt
├── tests/                 # Test suite
│   ├── __init__.py
│   └── test_translator.py
├── pyproject.toml         # Project dependencies (hatch)
├── pytest.ini             # Pytest configuration
├── requirements-dev.txt   # Development dependencies
└── .env.example           # Environment variable template
```

## API Conventions

### Request Models
- Use Pydantic `BaseModel` for all request bodies
- Include type hints for all fields
- Document each field with `Field(..., description="...")`

### Response Models
- Include `success` boolean field
- Include `error` field for failure cases
- Use `response_model` parameter on endpoint decorators

### Error Responses
- Return HTTP 4xx for client errors
- Return HTTP 5xx for server errors
- Use FastAPI's `HTTPException` for standard HTTP errors

## Dependencies Management

```bash
# Add a new dependency
hatch add <package-name>

# Remove a dependency
hatch remove <package-name>

# Update dependencies
hatch update

# Build the package
hatch build
```

## CI/CD Considerations

- Tests must pass before merging
- Code coverage should be maintained ≥80%
- Linting: `pylint app/` (if added to project)
- Type checking: Consider adding `mypy` for stricter type checking

## Common Patterns

### FastAPI Endpoint Pattern
```python
@app.post("/endpoint", response_model=ResponseModel)
async def endpoint(request: RequestModel):
    logger.info(f"Processing {request.field}")
    
    try:
        result = await some_async_operation(request)
        logger.info("Operation completed successfully")
        return ResponseModel(success=True, data=result)
    except SpecificError as e:
        logger.error(f"Operation failed: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
```

### Async Pattern
```python
async def async_operation(param: str) -> ResultType:
    try:
        result = await some_async_call(param)
        return result
    except Exception as e:
        logger.error(f"Operation failed: {e}", exc_info=True)
        raise
```
