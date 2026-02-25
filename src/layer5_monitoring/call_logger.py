"""
Call Logger - Structured logging for calls (local file storage, no AWS)
"""
import logging
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional

from src.config import settings

logger = logging.getLogger(__name__)


class CallLogger:
    """Structured call logging - saves to local directory"""
    
    def __init__(self):
        self.logs_dir = Path(settings.local_logs_dir)
        self.logs_dir.mkdir(parents=True, exist_ok=True)
    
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
        self._save_log(call_id, log_entry)
    
    def log_call_event(self, call_id: str, event_type: str, event_data: Dict[str, Any]):
        """Log call event"""
        log_entry = {
            "call_id": call_id,
            "event": event_type,
            "timestamp": datetime.now().isoformat(),
            **event_data
        }
        
        logger.info(f"Call event: {json.dumps(log_entry)}")
        self._save_log(call_id, log_entry)
    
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
        self._save_log(call_id, log_entry)
    
    def _save_log(self, call_id: str, log_entry: Dict[str, Any]):
        """Save log entry to local directory"""
        try:
            call_dir = self.logs_dir / "calls" / call_id
            call_dir.mkdir(parents=True, exist_ok=True)
            filename = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            filepath = call_dir / filename
            with open(filepath, "w") as f:
                json.dump(log_entry, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save log locally: {e}")
