# FastAPI Task Management Microservice

A production-ready FastAPI microservice for managing tasks with advanced status transition and priority logic, containerized with Docker.

## Features
- **CRUD Operations**: Create, Read, Update, Delete tasks.
- **Priority Auto-Balancing**: Automatically shifts conflicting priorities downwards.
- **Status Logic**: Strict transition rules (Completed -> Pending/In Progress is missing/rejected) and auto-timestamping.
- **Background Tasks**: Logs task completion to file.
- **Dockerized**: Multi-stage build, non-root user, optimized size.
- **Persistence**: SQLite database with volume mounting.

## Setup & Run

### 1. Prerequisites
- Docker and Docker Compose installed.

### 2. Run with Docker Compose
- go to docker folder and run:
```bash
docker-compose up --build
```
The service will be available at `http://localhost:8080`.

### 3. API Documentation
- Swagger UI: [http://localhost:8080/docs](http://localhost:8080/docs)
- ReDoc: [http://localhost:8080/redoc](http://localhost:8080/redoc)

### 4. Running Tests (Local)
- Create a virtual environment and install dependencies:
```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Structure
- `app/`: Application code.
    - `main.py`: Entry point.
    - `models.py`: Database models.
    - `routers/`: API endpoints.
    - `crud.py`: Business logic.
- `docker/`: Docker configuration.
- `data/`: SQLite database storage (mounted volume).
- `logs/`: Application logs (mounted volume).

## API Endpoints
- `POST /tasks/`: Create a new task.
- `GET /tasks/`: List tasks with pagination and filtering.
- `GET /tasks/search`: Dedicated search endpoint.
- `GET /tasks/{id}`: Get task details.
- `PUT /tasks/{id}`: Update task.
- `DELETE /tasks/{id}`: Delete task.
