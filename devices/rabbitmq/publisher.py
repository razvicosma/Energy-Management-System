import pika
import json
import os
from uuid import UUID

# RabbitMQ configuration
RABBITMQ_HOST = os.getenv('RABBITMQ_HOST')
RABBITMQ_PORT = int(os.getenv('RABBITMQ_PORT'))
RABBITMQ_USER = os.getenv('RABBITMQ_DEFAULT_USER')
RABBITMQ_PASS = os.getenv('RABBITMQ_DEFAULT_PASS')

DEVICE_EVENTS_EXCHANGE_NAME = 'device_events'
EXCHANGE_TYPE = 'direct'

def _publish_event(event_type: str, device: dict):
    try:
        credentials = pika.PlainCredentials(RABBITMQ_USER, RABBITMQ_PASS)
        parameters = pika.ConnectionParameters(
            host=RABBITMQ_HOST,
            port=RABBITMQ_PORT,
            credentials=credentials
        )
        connection = pika.BlockingConnection(parameters)
        channel = connection.channel()
        channel.exchange_declare(exchange=DEVICE_EVENTS_EXCHANGE_NAME, exchange_type=EXCHANGE_TYPE, durable=True)

        message = {
            "event_type": event_type,
            "device_id": str(device.get("id")),
            "max_consumption": device.get("max_consumption"),
            "owner_id": str(device.get("owner_id"))
        }

        routing_key = f'device.{event_type.split("_")[1]}' # device.created, device.updated

        channel.basic_publish(
            exchange=DEVICE_EVENTS_EXCHANGE_NAME,
            routing_key=routing_key,
            body=json.dumps(message),
            properties=pika.BasicProperties(delivery_mode=2)
        )
        print(f" Published {event_type} event for device ID: {device.get('id')}")
        connection.close()
    except Exception as e:
        print(f" Error publishing {event_type} event: {e}")

def publish_device_created_event(device):
    _publish_event("device_created", device.model_dump())

def publish_device_updated_event(device):
    _publish_event("device_updated", device.model_dump())

def publish_device_deleted_event(device_id: UUID):
    try:
        credentials = pika.PlainCredentials(RABBITMQ_USER, RABBITMQ_PASS)
        parameters = pika.ConnectionParameters(
            host=RABBITMQ_HOST,
            port=RABBITMQ_PORT,
            credentials=credentials
        )
        connection = pika.BlockingConnection(parameters)
        channel = connection.channel()
        channel.exchange_declare(exchange=DEVICE_EVENTS_EXCHANGE_NAME, exchange_type=EXCHANGE_TYPE, durable=True)

        message = {
            "event_type": "device_deleted",
            "device_id": str(device_id),
        }
        channel.basic_publish(
            exchange=DEVICE_EVENTS_EXCHANGE_NAME,
            routing_key='device.deleted',
            body=json.dumps(message),
            properties=pika.BasicProperties(delivery_mode=2)
        )
        print(f" Published device_deleted event for device ID: {device_id}")
        connection.close()
    except Exception as e:
        print(f" Error publishing device_deleted event: {e}")
