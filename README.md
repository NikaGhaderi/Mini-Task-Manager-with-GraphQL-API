# Mini Task Manager — GraphQL API

A small GraphQL service for managing daily tasks: create, edit, delete, and
move tasks between `TODO`, `DOING`, and `DONE`. Each task has a title,
an optional description, an optional due date, and a set of tags
(many-to-many relationship between `Task` and `Tag`).

## Setup

```bash
python -m venv .venv
.venv/Scripts/pip install -r requirements.txt   # Windows
# source .venv/bin/activate && pip install -r requirements.txt   # macOS/Linux
```

## Running the server

```bash
.venv/Scripts/python -m uvicorn app.main:app --reload --port 8000
```

Open `http://127.0.0.1:8000/graphql` in a browser to use the built-in
GraphiQL explorer, or POST queries directly to that URL.

Optionally load sample data first:

```bash
.venv/Scripts/python -m app.seed
```

## Running the tests

```bash
.venv/Scripts/python -m pytest -v
```

## Example operations

Create a task:
```graphql
mutation {
  createTask(input: { title: "Write report", dueDate: "2026-08-01", tags: ["work", "urgent"] }) {
    id
    title
    status
    tags { name }
  }
}
```

List tasks filtered by status:
```graphql
query {
  tasks(status: DOING) {
    id
    title
    status
  }
}
```

Fetch a single task:
```graphql
query {
  task(id: "1") {
    title
    description
    dueDate
    tags { name }
  }
}
```

Change a task's status:
```graphql
mutation {
  updateTaskStatus(id: "1", status: DONE) {
    id
    status
  }
}
```

Edit and delete a task:
```graphql
mutation {
  updateTask(id: "1", input: { title: "Write final report" }) {
    id
    title
  }
}

mutation {
  deleteTask(id: "1")
}
```

## Packages Used

- **FastAPI** — hosts the HTTP server and the `/graphql` endpoint; chosen because
  it is the framework already used throughout the course slides for both REST
  and GraphQL examples, and it gives free request-scoped dependency injection
  (used here to hand each GraphQL request its own database session).
- **Strawberry GraphQL (`strawberry-graphql[fastapi]`)** — the GraphQL schema
  and resolver library; chosen because it is one of the two libraries the
  assignment explicitly allows, is type-hint driven (schema types are plain
  Python classes with annotations, which keeps the Task/Tag schema easy to
  read and change), and integrates directly with FastAPI via `GraphQLRouter`.
- **SQLAlchemy** — the ORM used to model `Task` and `Tag` and their
  many-to-many relationship, and to talk to SQLite; chosen because it is the
  standard, well-documented Python ORM and makes the many-to-many
  `task_tags` association table straightforward to define and query.
- **SQLite** (via SQLAlchemy, no separate package) — the storage backend;
  chosen because the assignment explicitly allows "a lightweight database
  such as SQLite," and it requires no separate server process, keeping the
  project self-contained and easy to grade.
- **pytest** — the test runner used for every test in this project; chosen
  because it is the de facto standard Python testing tool and supports
  fixtures (used here for the shared in-memory test database and the
  FastAPI test client).
- **httpx** — an indirect dependency required by FastAPI's `TestClient` for
  making in-process HTTP requests in tests; listed explicitly because the
  test suite exercises the API exactly as a real client would, over HTTP.
- **uvicorn** — the ASGI server used to actually run the FastAPI app during
  manual testing (`uvicorn app.main:app --reload`); not required by the
  automated test suite, only for interactive/manual exploration via
  GraphiQL.
