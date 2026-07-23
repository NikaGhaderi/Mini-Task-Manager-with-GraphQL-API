from app import models

CREATE = """
mutation($input: CreateTaskInput!) {
  createTask(input: $input) { id title status tags { name } }
}
"""

UPDATE = """
mutation($id: ID!, $input: UpdateTaskInput!) {
  updateTask(id: $id, input: $input) { id title tags { name } }
}
"""

DELETE = """
mutation($id: ID!) {
  deleteTask(id: $id)
}
"""

CHANGE_STATUS = """
mutation($id: ID!, $status: TaskStatus!) {
  updateTaskStatus(id: $id, status: $status) { id status }
}
"""


def test_create_task_persists_and_returns_task(db_session):
    from app.schema import schema

    result = schema.execute_sync(
        CREATE,
        variable_values={"input": {"title": "Write plan", "tags": ["work", "urgent"]}},
        context_value={"db": db_session},
    )

    assert result.errors is None
    data = result.data["createTask"]
    assert data["title"] == "Write plan"
    assert data["status"] == "TODO"
    assert {t["name"] for t in data["tags"]} == {"work", "urgent"}
    assert db_session.query(models.Task).count() == 1


def test_update_task_changes_title_and_tags(db_session):
    from app.schema import schema

    create_result = schema.execute_sync(
        CREATE,
        variable_values={"input": {"title": "Old", "tags": ["draft"]}},
        context_value={"db": db_session},
    )
    task_id = create_result.data["createTask"]["id"]

    result = schema.execute_sync(
        UPDATE,
        variable_values={"id": task_id, "input": {"title": "New", "tags": ["final"]}},
        context_value={"db": db_session},
    )

    assert result.errors is None
    assert result.data["updateTask"]["title"] == "New"
    assert {t["name"] for t in result.data["updateTask"]["tags"]} == {"final"}


def test_update_task_returns_none_for_missing_id(db_session):
    from app.schema import schema

    result = schema.execute_sync(
        UPDATE,
        variable_values={"id": "99999", "input": {"title": "x"}},
        context_value={"db": db_session},
    )

    assert result.errors is None
    assert result.data["updateTask"] is None


def test_delete_task_removes_row(db_session):
    from app.schema import schema

    create_result = schema.execute_sync(
        CREATE,
        variable_values={"input": {"title": "Temp"}},
        context_value={"db": db_session},
    )
    task_id = create_result.data["createTask"]["id"]

    result = schema.execute_sync(DELETE, variable_values={"id": task_id}, context_value={"db": db_session})

    assert result.errors is None
    assert result.data["deleteTask"] is True
    assert db_session.query(models.Task).count() == 0


def test_delete_task_returns_false_for_missing_id(db_session):
    from app.schema import schema

    result = schema.execute_sync(DELETE, variable_values={"id": "99999"}, context_value={"db": db_session})

    assert result.data["deleteTask"] is False


def test_update_task_status_changes_status(db_session):
    from app.schema import schema

    create_result = schema.execute_sync(
        CREATE,
        variable_values={"input": {"title": "Track"}},
        context_value={"db": db_session},
    )
    task_id = create_result.data["createTask"]["id"]

    result = schema.execute_sync(
        CHANGE_STATUS,
        variable_values={"id": task_id, "status": "DOING"},
        context_value={"db": db_session},
    )

    assert result.errors is None
    assert result.data["updateTaskStatus"]["status"] == "DOING"
