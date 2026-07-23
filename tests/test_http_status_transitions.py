CREATE_TASK_MUTATION = """
mutation($input: CreateTaskInput!) {
  createTask(input: $input) { id status }
}
"""

UPDATE_STATUS_MUTATION = """
mutation($id: ID!, $status: TaskStatus!) {
  updateTaskStatus(id: $id, status: $status) {
    id
    status
  }
}
"""


def test_new_task_starts_as_todo(client):
    resp = client.post(
        "/graphql", json={"query": CREATE_TASK_MUTATION, "variables": {"input": {"title": "Track me"}}}
    )
    assert resp.json()["data"]["createTask"]["status"] == "TODO"


def test_task_status_transitions_through_all_states(client):
    resp = client.post(
        "/graphql", json={"query": CREATE_TASK_MUTATION, "variables": {"input": {"title": "Track me"}}}
    )
    task_id = resp.json()["data"]["createTask"]["id"]

    for target_status in ["DOING", "DONE", "TODO"]:
        resp = client.post(
            "/graphql",
            json={
                "query": UPDATE_STATUS_MUTATION,
                "variables": {"id": task_id, "status": target_status},
            },
        )
        data = resp.json()["data"]["updateTaskStatus"]
        assert data["status"] == target_status


def test_update_status_returns_null_for_unknown_id(client):
    resp = client.post(
        "/graphql",
        json={"query": UPDATE_STATUS_MUTATION, "variables": {"id": "9999", "status": "DONE"}},
    )
    data = resp.json()

    assert "errors" not in data, data
    assert data["data"]["updateTaskStatus"] is None


def test_update_status_returns_null_for_non_numeric_id(client):
    resp = client.post(
        "/graphql",
        json={
            "query": UPDATE_STATUS_MUTATION,
            "variables": {"id": "not-a-number", "status": "DONE"},
        },
    )
    data = resp.json()

    assert "errors" not in data, data
    assert data["data"]["updateTaskStatus"] is None
