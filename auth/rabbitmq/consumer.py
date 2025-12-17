import pika
import json
import os
import time
from data.database import SessionLocal
from services.auth_service import AuthService

RABBITMQ_HOST = os.getenv('RABBITMQ_HOST')
RABBITMQ_PORT = int(os.getenv('RABBITMQ_PORT'))
RABBITMQ_USER = os.getenv('RABBITMQ_DEFAULT_USER')
RABBITMQ_PASS = os.getenv('RABBITMQ_DEFAULT_PASS')

SYNC_EXCHANGE_NAME = 'synchronization_exchange'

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
            
            channel.exchange_declare(exchange=SYNC_EXCHANGE_NAME, exchange_type='fanout', durable=True)
            
            # Declare a durable queue
            queue_name = 'auth_queue'
            channel.queue_declare(queue=queue_name, durable=True)
            
            channel.queue_bind(exchange=SYNC_EXCHANGE_NAME, queue=queue_name)
            
            print(f"Auth consumer connected to RabbitMQ at {RABBITMQ_HOST}:{RABBITMQ_PORT}")
            
            def callback(ch, method, properties, body):
                db = SessionLocal()
                try:
                    data = json.loads(body)
                    event_type = data.get("event_type")
                    user_id = data.get("user_id")

                    if event_type == "user_created":
                        username = data.get("username")
                        hashed_password = data.get("hashed_password")
                        role = data.get("role")

                        print(f" Received user_created event for username: {username} (ID: {user_id})")
                        AuthService.create_user_from_event(db, user_id, username, hashed_password, role)
                        
                        ch.basic_ack(delivery_tag=method.delivery_tag)
                    elif event_type == "user_updated":
                        old_username = data.get("old_username")
                        new_username = data.get("new_username")

                        print(f" Received user_updated event for old username: {old_username} (ID: {user_id})")
                        AuthService.update_username_from_event(db, user_id, old_username, new_username)

                        ch.basic_ack(delivery_tag=method.delivery_tag)
                    elif event_type == "user_deleted":
                        username = data.get("username")

                        print(f" Received user_deleted event for username: {username} (ID: {user_id})")
                        AuthService.delete_user_from_event(db, user_id, username)

                        ch.basic_ack(delivery_tag=method.delivery_tag)
                    else:
                        print(f" Received unknown event type: {event_type}")
                        ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)

                except json.JSONDecodeError:
                    print(f" Received malformed JSON: {body}")
                    ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
                except Exception as e:
                    print(f" Error processing message: {e}")
                    ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
                finally:
                    db.close()

            channel.basic_consume(queue=queue_name, on_message_callback=callback)
            print(' Auth consumer waiting for messages.')
            channel.start_consuming()

        except pika.exceptions.AMQPConnectionError as e:
            print(f" Could not connect to RabbitMQ: {e}")
            time.sleep(5)
            print(" Retrying RabbitMQ connection...")
        except Exception as e:
            print(f" An unexpected error occurred in auth consumer thread: {e}")
            time.sleep(5)
            print(" Restarting auth consumer thread...")

if __name__ == "__main__":
    rabbitmq_consumer()
