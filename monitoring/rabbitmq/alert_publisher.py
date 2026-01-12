import pika
import json
import os
from datetime import datetime

RABBITMQ_HOST = os.getenv('RABBITMQ_HOST', 'rabbitmq')
RABBITMQ_PORT = int(os.getenv('RABBITMQ_PORT', 5672))
RABBITMQ_USER = os.getenv('RABBITMQ_DEFAULT_USER', 'guest')
RABBITMQ_PASS = os.getenv('RABBITMQ_DEFAULT_PASS', 'guest')

ALERTS_EXCHANGE = 'alerts_exchange'
OVERCONSUMPTION_ROUTING_KEY = 'device.overconsumption'


def publish_overconsumption_alert(
    device_id: str,
    user_id: str,
    threshold: float,
    current_value: float,
    message: str = None
) -> bool:
    try:
        credentials = pika.PlainCredentials(RABBITMQ_USER, RABBITMQ_PASS)
        parameters = pika.ConnectionParameters(
            host=RABBITMQ_HOST,
            port=RABBITMQ_PORT,
            credentials=credentials
        )
        connection = pika.BlockingConnection(parameters)
        channel = connection.channel()
        
        # Declare the exchange
        channel.exchange_declare(
            exchange=ALERTS_EXCHANGE,
            exchange_type='direct',
            durable=True
        )
        
        alert_data = {
            "device_id": device_id,
            "user_id": user_id,
            "alert_type": "overconsumption",
            "message": message or f"Device {device_id} exceeded consumption threshold",
            "threshold": threshold,
            "current_value": current_value,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        channel.basic_publish(
            exchange=ALERTS_EXCHANGE,
            routing_key=OVERCONSUMPTION_ROUTING_KEY,
            body=json.dumps(alert_data),
            properties=pika.BasicProperties(
                delivery_mode=2  # Make message persistent
            )
        )
        
        connection.close()
        print(f"[AlertPublisher] Published overconsumption alert for device {device_id}")
        return True
        
    except Exception as e:
        print(f"[AlertPublisher] Failed to publish alert: {e}")
        return False
