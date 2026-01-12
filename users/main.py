from fastapi import FastAPI
from controllers import person_router
from data.database import Base, engine

app = FastAPI(
    title="Users API",
    description="This API is used to manage information about users.",
    openapi_url="/users/openapi.json"
)

@app.on_event("startup")
def startup_event():
    Base.metadata.create_all(bind=engine)

app.include_router(person_router.router)