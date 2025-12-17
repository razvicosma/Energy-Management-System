import pika
import json
import os
import time
from data.database import SessionLocal
from services import monitoring_service

RABBITMQ_HOST = os.getenv('RABBITMQ_HOST')
RABBITMQ_PORT = int(os.getenv('RABBITMQ_PORT'))
RABBITMQ_USER = os.getenv('RABBITMQ_DEFAULT_USER')
RABBITMQ_PASS = os.getenv('RABBITMQ_DEFAULT_PASS')

QUEUE_NAME = os.getenv('DEVICE_DATA_QUEUE', 'device_data_queue')
EXCHANGE_NAME = 'device_data_exchange'

def rabbitmq_consumer():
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
            
            channel.exchange_declare(exchange=EXCHANGE_NAME, exchange_type='direct')
            channel.queue_declare(queue=QUEUE_NAME, durable=True)
            channel.queue_bind(exchange=EXCHANGE_NAME, queue=QUEUE_NAME, routing_key=QUEUE_NAME)
            
            print(f"Connected to RabbitMQ for device data at {RABBITMQ_HOST}:{RABBITMQ_PORT}")
            
            def callback(ch, method, properties, body):
                db = SessionLocal()
                try:
                    if monitoring_service.process_consumption_message(db, body):
                        ch.basic_ack(delivery_tag=method.delivery_tag)
                    else:
                        ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
                finally:
                    db.close()

            channel.basic_consume(queue=QUEUE_NAME, on_message_callback=callback)
            print(' Waiting for device data messages. To exit press CTRL+C')
            channel.start_consuming()

        except pika.exceptions.AMQPConnectionError as e:
            print(f" Could not connect to RabbitMQ for device data: {e}")
            time.sleep(5)
            print(" Retrying RabbitMQ connection...")
        except Exception as e:
            print(f" An unexpected error occurred in device data consumer thread: {e}")
            time.sleep(5)
            print(" Restarting device data consumer thread...")

# This new consumer handles device lifecycle events (e.g., deletion)
def device_events_consumer():
    DEVICE_EVENTS_EXCHANGE = 'device_events'
    DELETE_QUEUE_NAME = 'monitoring_delete_queue'
    DELETE_ROUTING_KEY = 'device.deleted'

    while True:
        print("[DEBUG] Device Events Consumer thread started loop")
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

            channel.exchange_declare(exchange=DEVICE_EVENTS_EXCHANGE, exchange_type='direct', durable=True)
            channel.queue_declare(queue=DELETE_QUEUE_NAME, durable=True)
            channel.queue_bind(exchange=DEVICE_EVENTS_EXCHANGE, queue=DELETE_QUEUE_NAME, routing_key=DELETE_ROUTING_KEY)

            print(f"Connected to RabbitMQ for device events at {RABBITMQ_HOST}:{RABBITMQ_PORT}")

            def callback(ch, method, properties, body):
                print(f"[DEBUG] Received message in device events consumer: {body}")
                db = SessionLocal()
                try:
                    message_data = json.loads(body)
                    event_type = message_data.get("event_type")
                    device_id_str = message_data.get("device_id")

                    if not device_id_str:
                         print(f" [x] Missing device_id in event: {body}")
                         ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
                         return

                    from services import monitoring_service
                    from repositories import monitored_device_repository
                    from uuid import UUID
                    
                    try:
                        device_id = UUID(device_id_str)
                    except ValueError:
                         print(f" [x] Invalid UUID format: {device_id_str}")
                         ch.basic_ack(delivery_tag=method.delivery_tag) # Ack invalid messages to clear queue
                         return

                    if event_type == "device_created" or event_type == "device_updated":
                        max_consumption = message_data.get("max_consumption")
                        owner_id_str = message_data.get("owner_id")
                        
                        if max_consumption is not None and owner_id_str:
                             owner_id = UUID(owner_id_str)
                             monitoring_service.create_or_update_device(db, device_id, max_consumption, owner_id)
                             print(f" Synced device {event_type}: {device_id}")
                             ch.basic_ack(delivery_tag=method.delivery_tag)
                        else:
                             print(f" [x] Missing data for device sync: {body}")
                             ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
                             
                    elif event_type == "device_deleted":
                        print(f" Received device_deleted event for device_id: {device_id}")
                        monitoring_service.delete_consumption_for_device(db, device_id_str)
                        print(f" Deleted monitored device: {device_id}")
                        ch.basic_ack(delivery_tag=method.delivery_tag)
                        
                    else:
                        print(f" [x] Unhandled device event: {body}")
                        ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
                        
                except Exception as e:
                    print(f" Error processing device event message: {e}")
                    ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
                finally:
                    db.close()
            
            # Explicitly bind all event keys because 'direct' exchange does not support wildcards
            channel.queue_bind(exchange=DEVICE_EVENTS_EXCHANGE, queue=DELETE_QUEUE_NAME, routing_key='device.created')
            channel.queue_bind(exchange=DEVICE_EVENTS_EXCHANGE, queue=DELETE_QUEUE_NAME, routing_key='device.updated')
            # channel.queue_bind(exchange=DEVICE_EVENTS_EXCHANGE, queue=DELETE_QUEUE_NAME, routing_key='device.#') # Wildcard ignored on direct
            
            channel.basic_consume(queue=DELETE_QUEUE_NAME, on_message_callback=callback)
            print(' Waiting for device event messages. To exit press CTRL+C')
            channel.start_consuming()

        except pika.exceptions.AMQPConnectionError as e:
            print(f" Could not connect to RabbitMQ for device events: {e}")
            time.sleep(5)
            print(" Retrying RabbitMQ connection...")
        except Exception as e:
            print(f" An unexpected error occurred in device events consumer thread: {e}")
            time.sleep(5)
            print(" Restarting device events consumer thread...")