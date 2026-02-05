# Backend API

FastAPI backend for Deal Intake & Explorer.

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your database URL
```

3. Make sure PostgreSQL is running and accessible.

4. Run the server:
```bash
uvicorn app.main:app --reload
```

The API will be available at http://localhost:8000

API documentation: http://localhost:8000/docs

## Running Tests

```bash
python3 app/test_normalize.py
```

Or with pytest:
```bash
pytest app/test_normalize.py -v
```

**Note**: On macOS, use `python3` instead of `python`.

## Project Structure

- `app/main.py`: FastAPI application and routes
- `app/models.py`: SQLAlchemy database models
- `app/schemas.py`: Pydantic schemas for request/response validation
- `app/normalize.py`: Data normalization logic
- `app/database.py`: Database connection and session management
- `app/test_normalize.py`: Unit tests for normalization functions

