Todo Flask API Enhancement

Original Project

This project is a Flask-based Todo List web application.

Added Features

I enhanced the application by adding:

- REST API CRUD functionality
- Swagger/OpenAPI documentation
- Pytest unit testing
- HTTP status code handling
- JSON API responses

API Endpoints

GET Todos

GET /api/todos

Create Todo

POST /api/todos

Update Todo

PUT /api/todos/{id}

Delete Todo

DELETE /api/todos/{id}

Swagger Documentation

Run the application and open:

http://127.0.0.1:5000/swagger

Installation

Install dependencies:

pip install -r requirements.txt

Run the application:

python app.py

Testing

Run tests:

pytest

Run coverage:

pytest --cov=app --cov-report=term-missing