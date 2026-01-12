from fastapi import FastAPI
from controllers.chat_router import router
from services.connection_manager import manager
from rabbitmq.alert_consumer import AlertConsumer
import threading
import asyncio

app = FastAPI(
    title="Chat API",
    description="Customer Support Chat API with WebSocket support for real-time messaging and device alerts.",
    openapi_url="/chat/openapi.json"
)

app.include_router(router, prefix="/chat")


async def handle_alert(alert_data: dict):
    """Handle incoming alerts from RabbitMQ and forward to WebSocket clients."""
    user_id = alert_data.get("user_id")
    if user_id:
        await manager.send_alert(user_id, {
            "type": "alert",
            "alert": alert_data
        })
        print(f"[ChatService] Forwarded alert to user {user_id}")


@app.on_event("startup")
async def startup_event():
    """Start the RabbitMQ alert consumer on application startup."""
    # Get the current event loop
    loop = asyncio.get_event_loop()
    
    # Create and configure the alert consumer
    alert_consumer = AlertConsumer(on_alert_callback=handle_alert)
    alert_consumer.set_event_loop(loop)
    
    # Start consumer in background thread
    consumer_thread = threading.Thread(target=alert_consumer.start_consuming, daemon=True)
    consumer_thread.start()
    print("[ChatService] Alert consumer thread started")


@app.get("/")
def root():
    return {"message": "Chat service running"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}
