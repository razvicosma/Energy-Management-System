import pika
import json
import os
import time
import asyncio
from typing import Callable

RABBITMQ_HOST = os.getenv('RABBITMQ_HOST', 'rabbitmq')
RABBITMQ_PORT = int(os.getenv('RABBITMQ_PORT', 5672))
RABBITMQ_USER = os.getenv('RABBITMQ_DEFAULT_USER', 'guest')
RABBITMQ_PASS = os.getenv('RABBITMQ_DEFAULT_PASS', 'guest')

ALERTS_EXCHANGE = 'alerts_exchange'
ALERTS_QUEUE = 'websocket_alerts_queue'
OVERCONSUMPTION_ROUTING_KEY = 'device.overconsumption'


class AlertConsumer:
    """RabbitMQ consumer for real-time alerts."""
    
    def __init__(self, on_alert_callback: Callable):
        """
        Initialize the alert consumer.
        
        Args:
            on_alert_callback: Async function to call when alert is received.
                               Signature: async def callback(alert_data: dict)
        """
        self.on_alert_callback = on_alert_callback
        self._loop = None
    
    def set_event_loop(self, loop):
        """Set the asyncio event loop for running async callbacks."""
        self._loop = loop
    
    def start_consuming(self):
        """Start consuming alerts from RabbitMQ. Run this in a background thread."""
        while True:
            try:
                credentials = pika.PlainCredentials(RABBITMQ_USER, RABBITMQ_PASS)
                parameters = pika.ConnectionParameters(
                    host=RABBITMQ_HOST,
                    port=RABBITMQ_PORT,
                    credentials=credentials,
                    heartbeat=600,
                    blocked_connection_timeout=300
                )
                connection = pika.BlockingConnection(parameters)
                channel = connection.channel()
                
                # Declare exchange and queue for alerts
                channel.exchange_declare(
                    exchange=ALERTS_EXCHANGE, 
                    exchange_type='direct',
                    durable=True
                )
                channel.queue_declare(queue=ALERTS_QUEUE, durable=True)
                channel.queue_bind(
                    exchange=ALERTS_EXCHANGE, 
                    queue=ALERTS_QUEUE, 
                    routing_key=OVERCONSUMPTION_ROUTING_KEY
                )
                
                print(f"[AlertConsumer] Connected to RabbitMQ at {RABBITMQ_HOST}:{RABBITMQ_PORT}")
                print(f"[AlertConsumer] Listening for alerts on {ALERTS_EXCHANGE}/{OVERCONSUMPTION_ROUTING_KEY}")
                
                def callback(ch, method, properties, body):
                    try:
                        alert_data = json.loads(body)
                        print(f"[AlertConsumer] Received alert: {alert_data}")
                        
                        # Run the async callback in the main event loop
                        if self._loop and self.on_alert_callback:
                            asyncio.run_coroutine_threadsafe(
                                self.on_alert_callback(alert_data),
                                self._loop
                            )
                        
                        ch.basic_ack(delivery_tag=method.delivery_tag)
                    except json.JSONDecodeError:
                        print(f"[AlertConsumer] Invalid JSON received: {body}")
                        ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
                    except Exception as e:
                        print(f"[AlertConsumer] Error processing alert: {e}")
                        ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
                
                channel.basic_consume(queue=ALERTS_QUEUE, on_message_callback=callback)
                channel.start_consuming()
                
            except pika.exceptions.AMQPConnectionError as e:
                print(f"[AlertConsumer] Could not connect to RabbitMQ: {e}")
                time.sleep(5)
                print("[AlertConsumer] Retrying RabbitMQ connection...")
            except Exception as e:
                print(f"[AlertConsumer] Unexpected error: {e}")
                time.sleep(5)
                print("[AlertConsumer] Restarting consumer...")
