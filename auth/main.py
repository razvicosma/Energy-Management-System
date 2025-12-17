from fastapi import FastAPI
from controllers.auth_router import router
from data.database import Base, engine
import threading
from rabbitmq.consumer import rabbitmq_consumer

app = FastAPI(
    title="Auth API",
    description="This API handles user authentication, including registration, login, and role management.",
    openapi_url="/auth/openapi.json"
)

@app.on_event("startup")
def startup_event():
    # Create DB tables on startup
    Base.metadata.create_all(bind=engine)
    
    consumer_thread = threading.Thread(target=rabbitmq_consumer, daemon=True)
    consumer_thread.start()

app.include_router(router)

@app.get("/")
def root():
    return {"message": "Auth service running"}
