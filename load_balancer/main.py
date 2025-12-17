import pika
import os
import json
import time
import hashlib

# Configuration
RABBITMQ_HOST = os.getenv('RABBITMQ_HOST', 'rabbitmq')
RABBITMQ_PORT = int(os.getenv('RABBITMQ_PORT', 5672))
RABBITMQ_USER = os.getenv('RABBITMQ_DEFAULT_USER', 'guest')
RABBITMQ_PASS = os.getenv('RABBITMQ_DEFAULT_PASS', 'guest')

INPUT_QUEUE = 'device_data_queue'
INPUT_EXCHANGE = 'device_data_exchange'

OUTPUT_QUEUES = [
    'monitoring_queue_1',
    'monitoring_queue_2',
    'monitoring_queue_3'
]

def get_target_queue(device_id):
    # Simple hash-based distribution
    hash_val = int(hashlib.md5(device_id.encode()).hexdigest(), 16)
    index = hash_val % len(OUTPUT_QUEUES)
    return OUTPUT_QUEUES[index]

def connect_rabbitmq():
    credentials = pika.PlainCredentials(RABBITMQ_USER, RABBITMQ_PASS)
    parameters = pika.ConnectionParameters(
        host=RABBITMQ_HOST,
        port=RABBITMQ_PORT,
        credentials=credentials,
        heartbeat=600,
        blocked_connection_timeout=300
    )
    return pika.BlockingConnection(parameters)

def main():
    print("Load Balancer Service Started")
    
    while True:
        try:
            connection = connect_rabbitmq()
            channel = connection.channel()

            # Declare input exchange and queue
            channel.exchange_declare(exchange=INPUT_EXCHANGE, exchange_type='direct')
            channel.queue_declare(queue=INPUT_QUEUE, durable=True)
            channel.queue_bind(exchange=INPUT_EXCHANGE, queue=INPUT_QUEUE, routing_key=INPUT_QUEUE)

            # Declare output queues
            for q in OUTPUT_QUEUES:
                channel.queue_declare(queue=q, durable=True)

            print(f"Connected to RabbitMQ. Listening on {INPUT_QUEUE}, routing to {OUTPUT_QUEUES}")

            def callback(ch, method, properties, body):
                try:
                    data = json.loads(body)
                    device_id = data.get('device_id')
                    
                    if device_id:
                        target_queue = get_target_queue(device_id)
                        
                        ch.basic_publish(
                            exchange='',
                            routing_key=target_queue,
                            body=body,
                            properties=properties
                        )
                        print(f" [x] Routed device {device_id} to {target_queue}")
                        ch.basic_ack(delivery_tag=method.delivery_tag)
                    else:
                        print(" [!] Message missing device_id, dropping.")
                        ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
                        
                except Exception as e:
                    print(f" [!] Error processing message: {e}")
                    ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)

            channel.basic_qos(prefetch_count=1)
            channel.basic_consume(queue=INPUT_QUEUE, on_message_callback=callback)
            channel.start_consuming()

        except pika.exceptions.AMQPConnectionError as e:
            print(f"Connection lost, retrying in 5s: {e}")
            time.sleep(5)
        except Exception as e:
            print(f"Unexpected error, retrying in 5s: {e}")
            time.sleep(5)

if __name__ == "__main__":
    main()
