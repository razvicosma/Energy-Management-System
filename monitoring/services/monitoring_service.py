from sqlalchemy.orm import Session
from repositories import consumption_repository, monitored_device_repository
from rabbitmq.alert_publisher import publish_overconsumption_alert
import json
import datetime
from uuid import UUID

def process_consumption_message(db: Session, message_body: str):
    try:
        data = json.loads(message_body)
        timestamp_str = data.get("timestamp")
        device_id_str = data.get("device_id")
        measurement_value = data.get("measurement_value")
        
        if not all([timestamp_str, device_id_str, measurement_value is not None]):
            print(f" Invalid message format: {data}")
            return False

        timestamp = datetime.datetime.fromisoformat(timestamp_str)
        
        # Store/update consumption data
        consumption = consumption_repository.create_or_update_consumption(
            db=db,
            device_id=device_id_str,
            timestamp=timestamp,
            measurement=measurement_value
        )
        
        print(f" Processed consumption for device {device_id_str} at {timestamp}")
        
        # Look up device metadata for alerts
        try:
            device_id_uuid = UUID(device_id_str)
            monitored_device = monitored_device_repository.get_monitored_device(db, device_id_uuid)
            
            if monitored_device:
                max_consumption = monitored_device.max_consumption
                user_id = str(monitored_device.owner_id)
                
                # Check for overconsumption and publish alert
                if consumption.hourly_value > max_consumption:
                    print(f" ALERT: Device {device_id_str} exceeded threshold ({consumption.hourly_value} > {max_consumption})")
                    publish_overconsumption_alert(
                        device_id=device_id_str,
                        user_id=user_id,
                        threshold=max_consumption,
                        current_value=consumption.hourly_value,
                        message=f"Device {device_id_str} exceeded hourly consumption threshold"
                    )
            else:
                 print(f" Warning: Device {device_id_str} not found in monitored_devices table. Alert skipped.")

        except ValueError:
            print(f" Invalid UUID format for device_id: {device_id_str}")
        
        return True

    except json.JSONDecodeError:
        print(f" Received malformed JSON: {message_body}")
        return False
    except Exception as e:
        print(f" Error processing message: {e}")
        print(f" Message body: {message_body}")
        return False


def get_consumption_for_device(db: Session, device_id: str, day: datetime.date):
    return consumption_repository.get_consumption_by_device_and_day(db, device_id, day)


def delete_consumption_for_device(db: Session, device_id: str):
    try:
        deleted_count = consumption_repository.delete_consumption_by_device_id(db, device_id)
        deleted_count += monitored_device_repository.delete_monitored_device(db, device_id)
        print(f" Deleted {deleted_count} consumption entries for device_id: {device_id}")
        return True
    except Exception as e:
        print(f" Error deleting consumption for device {device_id}: {e}")
        return False

def create_or_update_device(db: Session, device_id: str, max_consumption: float, owner_id: str):
    return monitored_device_repository.create_or_update_device(db, device_id, max_consumption, owner_id)