from app import models
from app.seed import seed


def test_seed_inserts_three_tasks(db_session):
    seed()
    assert db_session.query(models.Task).count() == 3


def test_seed_is_idempotent(db_session):
    seed()
    seed()
    assert db_session.query(models.Task).count() == 3
