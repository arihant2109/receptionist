"""
Metrics collection for monitoring
"""
import logging
from typing import Dict, Any
from prometheus_client import Counter, Histogram, Gauge

logger = logging.getLogger(__name__)

# Prometheus metrics
calls_total = Counter('voice_receptionist_calls_total', 'Total number of calls', ['outcome'])
call_duration = Histogram('voice_receptionist_call_duration_seconds', 'Call duration in seconds')
active_calls = Gauge('voice_receptionist_active_calls', 'Number of active calls')
intent_classifications = Counter('voice_receptionist_intents_total', 'Intent classifications', ['intent'])
stt_errors = Counter('voice_receptionist_stt_errors_total', 'STT errors')
tts_errors = Counter('voice_receptionist_tts_errors_total', 'TTS errors')
integration_errors = Counter('voice_receptionist_integration_errors_total', 'Integration errors', ['integration'])


class MetricsCollector:
    """Collects and exposes metrics"""
    
    def record_call_start(self):
        """Record call start"""
        active_calls.inc()
    
    def record_call_end(self, outcome: str, duration: float):
        """Record call end"""
        active_calls.dec()
        calls_total.labels(outcome=outcome).inc()
        call_duration.observe(duration)
    
    def record_intent(self, intent: str):
        """Record intent classification"""
        intent_classifications.labels(intent=intent).inc()
    
    def record_stt_error(self):
        """Record STT error"""
        stt_errors.inc()
    
    def record_tts_error(self):
        """Record TTS error"""
        tts_errors.inc()
    
    def record_integration_error(self, integration: str):
        """Record integration error"""
        integration_errors.labels(integration=integration).inc()
