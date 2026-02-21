import os
import json
import logging
from typing import Optional, Dict, Any

import boto3
from botocore.exceptions import BotoCoreError, ClientError

logger = logging.getLogger(__name__)

# Default to the provided FIFO queue URL; can be overridden by caller or env var
DEFAULT_QUEUE_URL = os.getenv("SQS_FIFO_URL")


def _sqs_client(region_name: Optional[str] = None):
    region = region_name or os.getenv("AWS_REGION", "us-east-1")
    return boto3.client(
        "sqs",
        region_name=region,
        aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
        aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY"),
        aws_session_token=os.getenv("AWS_SESSION_TOKEN"),
    )


def send_message_to_fifo(
    body: Dict[str, Any],
    message_group_id: str,
    queue_url: Optional[str] = None,
    deduplication_id: Optional[str] = None,
    message_attributes: Optional[Dict[str, Dict[str, str]]] = None,
    region_name: Optional[str] = None,
) -> Dict[str, Any]:
    """Send a JSON-serializable `body` to the specified FIFO queue.

    Parameters:
    - body: JSON-serializable payload.
    - message_group_id: required for FIFO queues to group ordered messages.
    - queue_url: optional SQS queue URL; defaults to `DEFAULT_QUEUE_URL`.
    - deduplication_id: optional MessageDeduplicationId (if your queue does not use
      content-based deduplication).
    - message_attributes: optional MessageAttributes dict per boto3 format.
    - region_name: optional AWS region override.

    Returns the boto3 `send_message` response dict on success, otherwise raises.
    """
    q = queue_url or DEFAULT_QUEUE_URL
    client = _sqs_client(region_name)
    try:
        params = {
            "QueueUrl": q,
            "MessageBody": json.dumps(body),
            "MessageGroupId": message_group_id,
        }
        if deduplication_id:
            params["MessageDeduplicationId"] = deduplication_id
        if message_attributes:
            params["MessageAttributes"] = message_attributes

        resp = client.send_message(**params)
        logger.info("Sent message to SQS FIFO %s MessageId=%s", q, resp.get("MessageId"))
        return resp
    except (BotoCoreError, ClientError) as exc:
        logger.exception("Failed to send message to SQS FIFO: %s", exc)
        raise


if __name__ == "__main__":
    # Quick local test helper — run `python app/services/sqs_sender.py` to send a sample message.
    sample = {"hello": "world"}
    try:
        result = send_message_to_fifo(sample, message_group_id="default")
        print("Sent message:", result.get("MessageId"))
    except Exception as e:
        print("Send failed:", e)
