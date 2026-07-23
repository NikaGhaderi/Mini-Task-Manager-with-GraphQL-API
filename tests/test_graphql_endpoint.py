def test_graphql_endpoint_accepts_introspection_query(client):
    query = "{ __schema { queryType { name } } }"
    resp = client.post("/graphql", json={"query": query})

    assert resp.status_code == 200
    data = resp.json()
    assert "errors" not in data
    assert data["data"]["__schema"]["queryType"]["name"] == "Query"


def test_create_and_list_tasks_round_trip_over_http(client):
    create_query = """
    mutation($input: CreateTaskInput!) {
      createTask(input: $input) { id title }
    }
    """
    resp = client.post(
        "/graphql", json={"query": create_query, "variables": {"input": {"title": "HTTP task"}}}
    )
    assert resp.status_code == 200
    assert resp.json()["data"]["createTask"]["title"] == "HTTP task"

    list_query = "{ tasks { title } }"
    resp = client.post("/graphql", json={"query": list_query})
    titles = [t["title"] for t in resp.json()["data"]["tasks"]]
    assert "HTTP task" in titles
