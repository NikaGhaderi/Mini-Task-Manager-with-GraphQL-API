CREATE_TASK_MUTATION = """
mutation($input: CreateTaskInput!) {
  createTask(input: $input) { id status }
}
"""

TASKS_QUERY = """
query($status: TaskStatus) {
  tasks(status: $status) { id title status }
}
"""

UPDATE_TASK_MUTATION = """
mutation($id: ID!, $input: UpdateTaskInput!) {
  updateTask(id: $id, input: $input) { id title }
}
"""

UPDATE_STATUS_MUTATION = """
mutation($id: ID!, $status: TaskStatus!) {
  updateTaskStatus(id: $id, status: $status) { id status }
}
"""

DELETE_TASK_MUTATION = """
mutation($id: ID!) {
  deleteTask(id: $id)
}
"""


def test_full_task_lifecycle(client):
    resp = client.post(
        "/graphql",
        json={
            "query": CREATE_TASK_MUTATION,
            "variables": {"input": {"title": "Ship feature", "tags": ["backend"]}},
        },
    )
    task_id = resp.json()["data"]["createTask"]["id"]
    assert resp.json()["data"]["createTask"]["status"] == "TODO"

    resp = client.post(
        "/graphql",
        json={"query": UPDATE_STATUS_MUTATION, "variables": {"id": task_id, "status": "DOING"}},
    )
    assert resp.json()["data"]["updateTaskStatus"]["status"] == "DOING"

    resp = client.post("/graphql", json={"query": TASKS_QUERY, "variables": {"status": "DOING"}})
    titles = [t["title"] for t in resp.json()["data"]["tasks"]]
    assert "Ship feature" in titles

    resp = client.post(
        "/graphql",
        json={
            "query": UPDATE_TASK_MUTATION,
            "variables": {"id": task_id, "input": {"title": "Ship feature v2"}},
        },
    )
    assert resp.json()["data"]["updateTask"]["title"] == "Ship feature v2"

    resp = client.post(
        "/graphql",
        json={"query": UPDATE_STATUS_MUTATION, "variables": {"id": task_id, "status": "DONE"}},
    )
    assert resp.json()["data"]["updateTaskStatus"]["status"] == "DONE"

    resp = client.post("/graphql", json={"query": DELETE_TASK_MUTATION, "variables": {"id": task_id}})
    assert resp.json()["data"]["deleteTask"] is True
