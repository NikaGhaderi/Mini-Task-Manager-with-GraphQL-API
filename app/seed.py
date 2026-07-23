from datetime import date

from app import models
from app.database import SessionLocal, init_db


def seed() -> None:
    init_db()
    db = SessionLocal()
    try:
        if db.query(models.Task).count() > 0:
            print("Database already has data, skipping seed.")
            return

        urgent = models.Tag(name="urgent")
        personal = models.Tag(name="personal")

        db.add_all(
            [
                models.Task(
                    title="Prepare slides for lecture",
                    description="Cover the Saga pattern and Docker",
                    due_date=date(2026, 8, 1),
                    status=models.TaskStatusEnum.TODO,
                    tags=[urgent],
                ),
                models.Task(
                    title="Buy groceries",
                    description="Milk, eggs, bread",
                    status=models.TaskStatusEnum.DOING,
                    tags=[personal],
                ),
                models.Task(
                    title="Submit assignment",
                    status=models.TaskStatusEnum.DONE,
                ),
            ]
        )
        db.commit()
        print("Seed data inserted.")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
