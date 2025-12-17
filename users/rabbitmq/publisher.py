import pika
import json
import os
from uuid import UUID

# RabbitMQ configuration
RABBITMQ_HOST = os.getenv('RABBITMQ_HOST')
RABBITMQ_PORT = int(os.getenv('RABBITMQ_PORT'))
RABBITMQ_USER = os.getenv('RABBITMQ_DEFAULT_USER')
RABBITMQ_PASS = os.getenv('RABBITMQ_DEFAULT_PASS')

SYNC_EXCHANGE_NAME = 'synchronization_exchange'

def publish_user_created_event(user_id: UUID, username: str, hashed_password: str, role: str):
    try:
        credentials = pika.PlainCredentials(RABBITMQ_USER, RABBITMQ_PASS)
        parameters = pika.ConnectionParameters(
            host=RABBITMQ_HOST,
            port=RABBITMQ_PORT,
            credentials=credentials
        )
        connection = pika.BlockingConnection(parameters)
        channel = connection.channel()
        channel.exchange_declare(exchange=SYNC_EXCHANGE_NAME, exchange_type='fanout', durable=True)

        message = {
            "event_type": "user_created",
            "user_id": str(user_id),
            "username": username,
            "hashed_password": hashed_password,
            "role": role
        }
        channel.basic_publish(
            exchange=SYNC_EXCHANGE_NAME,
            routing_key='',
            body=json.dumps(message),
            properties=pika.BasicProperties(delivery_mode=2)
        )
        print(f" Published user_created event for user: {username} (ID: {user_id})")
        connection.close()
    except Exception as e:
        print(f" Error publishing user_created event: {e}")

def publish_user_updated_event(user_id: UUID, old_username: str, new_username: str):
    try:
        credentials = pika.PlainCredentials(RABBITMQ_USER, RABBITMQ_PASS)
        parameters = pika.ConnectionParameters(
            host=RABBITMQ_HOST,
            port=RABBITMQ_PORT,
            credentials=credentials
        )
        connection = pika.BlockingConnection(parameters)
        channel = connection.channel()
        channel.exchange_declare(exchange=SYNC_EXCHANGE_NAME, exchange_type='fanout', durable=True)

        message = {
            "event_type": "user_updated",
            "user_id": str(user_id),
            "old_username": old_username,
            "new_username": new_username
        }
        channel.basic_publish(
            exchange=SYNC_EXCHANGE_NAME,
            routing_key='',
            body=json.dumps(message),
            properties=pika.BasicProperties(delivery_mode=2)
        )
        print(f" Published user_updated event for old username: {old_username}, new username: {new_username}")
        connection.close()
    except Exception as e:
        print(f" Error publishing user_updated event: {e}")

def publish_user_deleted_event(user_id: UUID, username: str):
    try:
        credentials = pika.PlainCredentials(RABBITMQ_USER, RABBITMQ_PASS)
        parameters = pika.ConnectionParameters(
            host=RABBITMQ_HOST,
            port=RABBITMQ_PORT,
            credentials=credentials
        )
        connection = pika.BlockingConnection(parameters)
        channel = connection.channel()
        channel.exchange_declare(exchange=SYNC_EXCHANGE_NAME, exchange_type='fanout', durable=True)

        message = {
            "event_type": "user_deleted",
            "user_id": str(user_id),
            "username": username
        }
        channel.basic_publish(
            exchange=SYNC_EXCHANGE_NAME,
            routing_key='',
            body=json.dumps(message),
            properties=pika.BasicProperties(delivery_mode=2)
        )
        print(f" Published user_deleted event for user ID: {user_id}, username: {username}")
        connection.close()
    except Exception as e:
        print(f" Error publishing user_deleted event: {e}")