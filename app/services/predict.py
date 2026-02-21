from app.constants.eventConstants import EVENT_NAMES
from app.services.sqs_sender import send_message_to_fifo
from logging import getLogger

logger = getLogger(__name__)



def predict(job_id: str, event_data: dict):
    """Enqueue a prediction request to SQS and return the enqueue response.

    This function intentionally does NOT call the model; it only sends an
    event to the configured FIFO queue for downstream processing.
    """
    print("Enqueuing prediction request...")

    # Dummy payload for required arguments
    payload = {
        "production_volume": event_data.get("production_volume"),
        "rain_sum": event_data.get("rain_sum"),
        "temperature_mean": event_data.get("temperature_mean"),
        "humidity_mean": event_data.get("humidity_mean"),
        "wind_speed_mean": event_data.get("wind_speed_mean"),
        "month": event_data.get("month"),
        "metadata": {
            "request_id": job_id
        }
    }

    try:
        resp = send_message_to_fifo({"eventName": EVENT_NAMES["WASTE/PREDICTION"], "eventData": payload}, message_group_id=EVENT_NAMES["WASTE/PREDICTION"])
        logger.info("Enqueued prediction request MessageId=%s", resp.get("MessageId"))
        return {"status": "enqueued", "message_id": resp.get("MessageId"), "sqs_response": resp}
    except Exception as exc:
        logger.exception("Failed to enqueue prediction request: %s", exc)
        return {"status": "error", "error": str(exc)}
