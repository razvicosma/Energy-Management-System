import pika
import json
import os
import time
from uuid import UUID
from data.database import SessionLocal
from repositories import known_user_repository

RABBITMQ_HOST = os.getenv('RABBITMQ_HOST')
RABBITMQ_PORT = int(os.getenv('RABBITMQ_PORT'))
RABBITMQ_USER = os.getenv('RABBITMQ_DEFAULT_USER')
RABBITMQ_PASS = os.getenv('RABBITMQ_DEFAULT_PASS')

SYNC_QUEUE_NAME = 'synchronization_queue'
SYNC_EXCHANGE_NAME = 'synchronization_exchange'

def sync_consumer():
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
            
            from services import device_service

            channel.exchange_declare(exchange=SYNC_EXCHANGE_NAME, exchange_type='fanout', durable=True)
            
            # Declare a durable queue for the fanout exchange
            queue_name = 'device_sync_queue'
            channel.queue_declare(queue=queue_name, durable=True)
            channel.queue_bind(exchange=SYNC_EXCHANGE_NAME, queue=queue_name)
            
            print(f"Connected to RabbitMQ for synchronization at {RABBITMQ_HOST}:{RABBITMQ_PORT}")
            
            def callback(ch, method, properties, body):
                db = SessionLocal()
                try:
                    message_data = json.loads(body)
                    event_type = message_data.get("event_type")
                    user_id_str = message_data.get("user_id")

                    if event_type == "user_created" and user_id_str:
                        user_id = UUID(user_id_str)
                        if not known_user_repository.get_known_user_by_id(db, user_id):
                            known_user_repository.create_known_user(db, user_id)
                            print(f" Synced new user: {user_id}")
                        else:
                            print(f" User {user_id} already known.")
                        ch.basic_ack(delivery_tag=method.delivery_tag)
                    elif event_type == "user_deleted" and user_id_str:
                        user_id = UUID(user_id_str)
                        device_service.delete_devices_by_owner_id_from_event(db, user_id)
                        device_service.delete_known_user_from_event(db, user_id)
                        print(f" Handled user_deleted event for user: {user_id}")
                        ch.basic_ack(delivery_tag=method.delivery_tag)
                    else:
                        print(f" Unhandled sync message: {body}")
                        ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
                except Exception as e:
                    print(f" Error processing sync message: {e}")
                    ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
                finally:
                    db.close()

            channel.basic_consume(queue=queue_name, on_message_callback=callback)
            print(' Waiting for synchronization messages. To exit press CTRL+C')
            channel.start_consuming()

        except pika.exceptions.AMQPConnectionError as e:
            print(f" Could not connect to RabbitMQ for synchronization: {e}")
            time.sleep(5)
            print(" Retrying RabbitMQ synchronization connection...")
        except Exception as e:
            print(f" An unexpected error occurred in sync consumer thread: {e}")
            time.sleep(5)
            print(" Restarting sync consumer thread...")