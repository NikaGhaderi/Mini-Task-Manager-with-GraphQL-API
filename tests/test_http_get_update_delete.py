CREATE_TASK_MUTATION = """
mutation($input: CreateTaskInput!) {
  createTask(input: $input) { id }
}
"""

TASK_BY_ID_QUERY = """
query($id: ID!) {
  task(id: $id) {
    id
    title
    description
    dueDate
    status
    tags { name }
  }
}
"""

UPDATE_TASK_MUTATION = """
mutation($id: ID!, $input: UpdateTaskInput!) {
  updateTask(id: $id, input: $input) {
    id
    title
    description
    tags { name }
  }
}
"""

DELETE_TASK_MUTATION = """
mutation($id: ID!) {
  deleteTask(id: $id)
}
"""


def _create_task(client, **input_fields):
    resp = client.post(
        "/graphql", json={"query": CREATE_TASK_MUTATION, "variables": {"input": input_fields}}
    )
    return resp.json()["data"]["createTask"]["id"]


def test_task_by_id_returns_matching_task(client):
    task_id = _create_task(
        client,
        title="Read book",
        description="Chapter 1",
        dueDate="2026-08-01",
        tags=["reading"],
    )

    resp = client.post("/graphql", json={"query": TASK_BY_ID_QUERY, "variables": {"id": task_id}})
    data = resp.json()["data"]["task"]

    assert data["title"] == "Read book"
    assert data["description"] == "Chapter 1"
    assert data["dueDate"] == "2026-08-01"
    assert data["tags"] == [{"name": "reading"}]


def test_task_by_id_returns_null_for_unknown_id(client):
    resp = client.post("/graphql", json={"query": TASK_BY_ID_QUERY, "variables": {"id": "9999"}})
    data = resp.json()

    assert "errors" not in data, data
    assert data["data"]["task"] is None


def test_task_by_id_returns_null_for_non_numeric_id(client):
    resp = client.post(
        "/graphql", json={"query": TASK_BY_ID_QUERY, "variables": {"id": "not-a-number"}}
    )
    data = resp.json()

    assert "errors" not in data, data
    assert data["data"]["task"] is None


def test_update_task_changes_title_description_and_tags(client):
    task_id = _create_task(client, title="Old title", tags=["draft"])

    variables = {
        "id": task_id,
        "input": {"title": "New title", "description": "Added later", "tags": ["final"]},
    }
    resp = client.post("/graphql", json={"query": UPDATE_TASK_MUTATION, "variables": variables})
    data = resp.json()["data"]["updateTask"]

    assert data["title"] == "New title"
    assert data["description"] == "Added later"
    assert {t["name"] for t in data["tags"]} == {"final"}


def test_update_task_returns_null_for_unknown_id(client):
    variables = {"id": "9999", "input": {"title": "Doesn't matter"}}
    resp = client.post("/graphql", json={"query": UPDATE_TASK_MUTATION, "variables": variables})
    data = resp.json()

    assert "errors" not in data, data
    assert data["data"]["updateTask"] is None


def test_update_task_returns_null_for_non_numeric_id(client):
    variables = {"id": "not-a-number", "input": {"title": "Doesn't matter"}}
    resp = client.post("/graphql", json={"query": UPDATE_TASK_MUTATION, "variables": variables})
    data = resp.json()

    assert "errors" not in data, data
    assert data["data"]["updateTask"] is None


def test_delete_task_removes_it(client):
    task_id = _create_task(client, title="To be deleted")

    resp = client.post("/graphql", json={"query": DELETE_TASK_MUTATION, "variables": {"id": task_id}})
    assert resp.json()["data"]["deleteTask"] is True

    resp = client.post("/graphql", json={"query": TASK_BY_ID_QUERY, "variables": {"id": task_id}})
    assert resp.json()["data"]["task"] is None


def test_delete_task_returns_false_for_unknown_id(client):
    resp = client.post("/graphql", json={"query": DELETE_TASK_MUTATION, "variables": {"id": "9999"}})
    assert resp.json()["data"]["deleteTask"] is False


def test_delete_task_returns_false_for_non_numeric_id(client):
    resp = client.post(
        "/graphql", json={"query": DELETE_TASK_MUTATION, "variables": {"id": "not-a-number"}}
    )
    data = resp.json()

    assert "errors" not in data, data
    assert data["data"]["deleteTask"] is False
