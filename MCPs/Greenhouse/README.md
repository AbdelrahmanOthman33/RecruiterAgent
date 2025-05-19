# Greenhouse MCP Server

A professional FastAPI-based server for interacting with the Greenhouse API. This server provides a clean interface for accessing Greenhouse's recruitment data and functionality.

## Features

- FastAPI-based REST API
- Type-safe data models using Pydantic
- Comprehensive test suite
- Environment-based configuration
- Clean architecture with separation of concerns

## Project Structure

```
greenhouse-mcp/
├── app/
│   ├── api/
│   │   ├── v1/
│   │   │   ├── endpoints/
│   │   │   │   └── activity_feed.py
│   ├── core/
│   │   ├── config.py
│   │   └── exceptions.py
│   ├── models/
│   │   └── activity_feed.py
│   ├── services/
│   │   └── greenhouse.py
│   └── main.py
├── tests/
│   ├── conftest.py
│   ├── test_api/
│   │   └── test_activity_feed.py
│   └── test_services/
│       └── test_greenhouse.py
├── .env.example
├── .gitignore
├── requirements.txt
├── requirements-dev.txt
└── README.md
```

## Setup

1. Clone the repository:
```bash
git clone <repository-url>
cd greenhouse-mcp
```

2. Create and activate a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
pip install -r requirements-dev.txt  # For development dependencies
```

4. Create a `.env` file:
```bash
cp .env.example .env
```
Then edit `.env` with your Greenhouse API credentials.

## Running the Server

```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`
API documentation will be available at `http://localhost:8000/docs`

## Running Tests

```bash
pytest
```

For test coverage:
```bash
pytest --cov=app tests/
```

## Development

1. Create a new branch for your feature
2. Write tests for your feature
3. Implement the feature
4. Ensure all tests pass
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details. 