CREATE_TASK_MUTATION = """
mutation($input: CreateTaskInput!) {
  createTask(input: $input) {
    id
    title
    description
    dueDate
    status
    tags { name }
  }
}
"""

TASKS_QUERY = """
query($status: TaskStatus) {
  tasks(status: $status) {
    id
    title
    status
  }
}
"""


def _create_task(client, title, tags=None):
    variables = {"input": {"title": title}}
    if tags:
        variables["input"]["tags"] = tags
    resp = client.post("/graphql", json={"query": CREATE_TASK_MUTATION, "variables": variables})
    data = resp.json()
    assert "errors" not in data, data
    return data["data"]["createTask"]


def _set_status(client, task_id, status):
    mutation = """
    mutation($id: ID!, $status: TaskStatus!) {
      updateTaskStatus(id: $id, status: $status) { id status }
    }
    """
    client.post("/graphql", json={"query": mutation, "variables": {"id": task_id, "status": status}})


def test_create_task_with_all_fields(client):
    variables = {
        "input": {
            "title": "Prepare slides",
            "description": "For Monday meeting",
            "dueDate": "2026-07-30",
            "tags": ["work", "urgent"],
        }
    }
    resp = client.post("/graphql", json={"query": CREATE_TASK_MUTATION, "variables": variables})
    data = resp.json()["data"]["createTask"]

    assert data["title"] == "Prepare slides"
    assert data["description"] == "For Monday meeting"
    assert data["dueDate"] == "2026-07-30"
    assert data["status"] == "TODO"
    assert {t["name"] for t in data["tags"]} == {"work", "urgent"}


def test_create_task_without_optional_fields_defaults_to_todo(client):
    data = _create_task(client, "Minimal task")

    assert data["title"] == "Minimal task"
    assert data["status"] == "TODO"
    assert data["tags"] == []


def test_tasks_query_returns_all_created_tasks(client):
    _create_task(client, "Task A")
    _create_task(client, "Task B")

    resp = client.post("/graphql", json={"query": TASKS_QUERY, "variables": {}})
    titles = {t["title"] for t in resp.json()["data"]["tasks"]}

    assert titles == {"Task A", "Task B"}


def test_tasks_query_filters_by_status(client):
    todo_task = _create_task(client, "Todo task")
    doing_task = _create_task(client, "Doing task")
    _set_status(client, doing_task["id"], "DOING")

    resp = client.post("/graphql", json={"query": TASKS_QUERY, "variables": {"status": "DOING"}})
    titles = [t["title"] for t in resp.json()["data"]["tasks"]]

    assert titles == ["Doing task"]
