import pika
import json
import time
import datetime
import os
import uuid
import random

# RabbitMQ connection details
RABBITMQ_HOST = os.getenv('RABBITMQ_HOST')
RABBITMQ_PORT = int(os.getenv('RABBITMQ_PORT'))
RABBITMQ_USER = os.getenv('RABBITMQ_DEFAULT_USER')
RABBITMQ_PASS = os.getenv('RABBITMQ_DEFAULT_PASS')

DEVICE_ID = os.getenv('DEVICE_ID')
SIMULATION_INTERVAL = int(os.getenv('SIMULATION_INTERVAL', 10)) # seconds 

QUEUE_NAME = 'device_data_queue'
EXCHANGE_NAME = 'device_data_exchange'

def connect_rabbitmq():
    credentials = pika.PlainCredentials(RABBITMQ_USER, RABBITMQ_PASS)
    parameters = pika.ConnectionParameters(
        host=RABBITMQ_HOST,
        port=RABBITMQ_PORT,
        credentials=credentials
    )
    connection = pika.BlockingConnection(parameters)
    channel = connection.channel()
    channel.exchange_declare(exchange=EXCHANGE_NAME, exchange_type='direct')
    channel.queue_declare(queue=QUEUE_NAME, durable=True)
    channel.queue_bind(exchange=EXCHANGE_NAME, queue=QUEUE_NAME, routing_key=QUEUE_NAME)
    return connection, channel

def get_consumption_range():
    """Returns a min/max consumption range based on the hour of the day."""
    current_hour = datetime.datetime.now().hour
    if 0 <= current_hour < 7:  # Night time (00:00 - 06:59)
        return 0.1, 0.5  # Low consumption
    elif 7 <= current_hour < 11:  # Morning (07:00 - 10:59)
        return 0.5, 1.5  # Medium consumption
    elif 11 <= current_hour < 19:  # Day time (11:00 - 18:59)
        return 0.3, 1.0  # Lower-medium consumption
    else:  # Evening (19:00 - 23:59)
        return 1.0, 2.5  # High consumption

def generate_measurement(device_id):
    """Generates a single measurement with realistic consumption patterns."""
    timestamp = datetime.datetime.now().isoformat()
    min_val, max_val = get_consumption_range()
    measurement_value = round(random.uniform(min_val, max_val), 4)
    return {
        "timestamp": timestamp,
        "device_id": str(device_id),
        "measurement_value": measurement_value
    }

def main():
    connection = None
    print("Device Data Simulator started.")
    print(f"Device ID: {DEVICE_ID}")
    print(f"Simulation Interval: {SIMULATION_INTERVAL} seconds")

    current_time = datetime.datetime.now()

    while True:
        try:
            connection, channel = connect_rabbitmq()
            print(f"Connected to RabbitMQ at {RABBITMQ_HOST}:{RABBITMQ_PORT}")

            while True:
                measurement = generate_measurement(DEVICE_ID)
                measurement["timestamp"] = current_time.isoformat()
                message = json.dumps(measurement)
                channel.basic_publish(
                    exchange=EXCHANGE_NAME,
                    routing_key=QUEUE_NAME,
                    body=message,
                    properties=pika.BasicProperties(delivery_mode=2)
                )
                print(f" [x] Sent: {message}")
                current_time += datetime.timedelta(minutes=10)
                time.sleep(10)

        except pika.exceptions.AMQPConnectionError as e:
            print(f"Could not connect to RabbitMQ: {e}")
            print("Retrying in 15 seconds...")
            time.sleep(15)
        except KeyboardInterrupt:
            print("Simulator stopped by user.")
            break
        except Exception as e:
            print(f"An unexpected error occurred: {e}")
            print("Retrying in 15 seconds...")
            time.sleep(15)
        finally:
            if connection and not connection.is_closed:
                connection.close()

if __name__ == "__main__":
    main()
