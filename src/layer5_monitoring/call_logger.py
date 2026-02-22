"""
Call Logger - Structured logging for calls
"""
import logging
import json
from datetime import datetime
from typing import Dict, Any, Optional
import boto3

from src.config import settings

logger = logging.getLogger(__name__)


class CallLogger:
    """Structured call logging"""
    
    def __init__(self):
        self.s3_client = None
        if settings.aws_access_key_id and settings.aws_s3_bucket:
            self.s3_client = boto3.client(
                's3',
                aws_access_key_id=settings.aws_access_key_id,
                aws_secret_access_key=settings.aws_secret_access_key,
                region_name=settings.aws_region
            )
    
    def log_call_start(self, call_id: str, call_data: Dict[str, Any]):
        """Log call start"""
        log_entry = {
            "call_id": call_id,
            "event": "call_start",
            "timestamp": datetime.now().isoformat(),
            "caller_phone": call_data.get("from"),
            "called_number": call_data.get("to")
        }
        
        logger.info(f"Call started: {json.dumps(log_entry)}")
        self._save_to_s3(call_id, log_entry)
    
    def log_call_event(self, call_id: str, event_type: str, event_data: Dict[str, Any]):
        """Log call event"""
        log_entry = {
            "call_id": call_id,
            "event": event_type,
            "timestamp": datetime.now().isoformat(),
            **event_data
        }
        
        logger.info(f"Call event: {json.dumps(log_entry)}")
        self._save_to_s3(call_id, log_entry)
    
    def log_call_end(
        self,
        call_id: str,
        outcome: str,
        duration: float,
        summary: Dict[str, Any]
    ):
        """Log call end"""
        log_entry = {
            "call_id": call_id,
            "event": "call_end",
            "timestamp": datetime.now().isoformat(),
            "outcome": outcome,
            "duration_seconds": duration,
            "summary": summary
        }
        
        logger.info(f"Call ended: {json.dumps(log_entry)}")
        self._save_to_s3(call_id, log_entry)
    
    def _save_to_s3(self, call_id: str, log_entry: Dict[str, Any]):
        """Save log entry to S3"""
        if self.s3_client:
            try:
                key = f"calls/{call_id}/{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
                self.s3_client.put_object(
                    Bucket=settings.aws_s3_bucket,
                    Key=key,
                    Body=json.dumps(log_entry),
                    ContentType='application/json'
                )
            except Exception as e:
                logger.error(f"Failed to save log to S3: {e}")
