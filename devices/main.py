from fastapi import FastAPI
from controllers import device_router
from data.database import Base, engine
import threading
from rabbitmq.consumer import sync_consumer

app = FastAPI(
    title="Devices API",
    description="This API is used to manage devices.",
    openapi_url="/devices/openapi.json"
)

@app.on_event("startup")
def startup_event():
    Base.metadata.create_all(bind=engine)
    
    consumer_thread = threading.Thread(target=sync_consumer, daemon=True)
    consumer_thread.start()

app.include_router(device_router.router)