from fastapi import Depends, FastAPI
from sqlalchemy.orm import Session
from strawberry.fastapi import GraphQLRouter

from app.database import get_db, init_db
from app.schema import schema


async def get_context(db: Session = Depends(get_db)):
    return {"db": db}


graphql_app = GraphQLRouter(schema, context_getter=get_context)

app = FastAPI(title="Mini Task Manager")
app.include_router(graphql_app, prefix="/graphql")


@app.on_event("startup")
def on_startup():
    init_db()


@app.get("/health")
def health():
    return {"status": "ok"}
