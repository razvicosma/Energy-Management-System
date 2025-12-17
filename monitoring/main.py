from fastapi import FastAPI
from controllers import consumption_router
from data.database import engine, Base
import threading
from rabbitmq.consumer import rabbitmq_consumer, device_events_consumer # Import both consumer functions
from entities.monitored_device import MonitoredDevice # Ensure entity is registered

app = FastAPI(
    title="Monitoring API",
    description="This API handles device energy consumption data.",
    openapi_url="/monitoring/openapi.json"
)

app.include_router(consumption_router.router)

@app.on_event("startup")
async def startup_event():
    # Create all tables in the database
    Base.metadata.create_all(bind=engine)
    
    # Thread for device data consumption
    consumption_consumer_thread = threading.Thread(target=rabbitmq_consumer, daemon=True)
    consumption_consumer_thread.start()

    # Thread for device lifecycle events
    device_events_consumer_thread = threading.Thread(target=device_events_consumer, daemon=True)
    device_events_consumer_thread.start()
