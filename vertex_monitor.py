import os
import json
import logging
from typing import Any, Dict, Optional
from google.cloud import logging as cloud_logging
from vertexai.generative_models import GenerativeModel

class VertexMonitor:
    def __init__(self, project_id: Optional[str] = None, service_name: Optional[str] = None, is_dedicated: bool = False):
        """
        Initialize the monitor. 
        If project_id or service_name are not provided, they are read from 
        GOOGLE_CLOUD_PROJECT and SERVICE_NAME environment variables.
        is_dedicated: Set to True if this service uses Provisioned Throughput (GSUs).
        """
        self.project_id = project_id or os.getenv("GOOGLE_CLOUD_PROJECT")
        self.service_name = service_name or os.getenv("SERVICE_NAME", "unknown-service")
        self.is_dedicated = is_dedicated
        
        if not self.project_id:
            raise ValueError("project_id must be provided or set in GOOGLE_CLOUD_PROJECT environment variable.")
            
        self.client = cloud_logging.Client(project=self.project_id)
        # Use a specific log name for monitoring
        self.logger_name = "vertex-usage-monitor"
        self.logger = self.client.logger(self.logger_name)

    def log_usage(self, model_name: str, usage_metadata: Any, metadata: Optional[Dict[str, str]] = None):
        """
        Logs token usage metadata to Cloud Logging in a structured format.
        """
        payload = {
            "service_name": self.service_name,
            "model_name": model_name,
            "usage_type": "dedicated" if self.is_dedicated else "shared",
            "prompt_token_count": getattr(usage_metadata, "prompt_token_count", 0),
            "candidates_token_count": getattr(usage_metadata, "candidates_token_count", 0),
            "total_token_count": getattr(usage_metadata, "total_token_count", 0),
        }
        if metadata:
            payload["custom_metadata"] = metadata

        self.logger.log_struct(
            payload,
            severity="INFO"
        )

def wrap_model_with_monitoring(model: GenerativeModel, monitor: VertexMonitor):
    """
    Wraps a GenerativeModel to automatically log usage after each generation.
    """
    original_generate_content = model.generate_content

    def monitored_generate_content(*args, **kwargs):
        response = original_generate_content(*args, **kwargs)
        try:
            monitor.log_usage(
                model_name=model._model_name.split('/')[-1],
                usage_metadata=response.usage_metadata
            )
        except Exception as e:
            # Don't fail the request if logging fails
            logging.error(f"Failed to log Vertex usage: {e}")
        return response

    model.generate_content = monitored_generate_content
    return model

# Example Usage:
# monitor = VertexMonitor(project_id="my-project", service_name="chatbot-v1")
# model = GenerativeModel("gemini-1.5-flash")
# model = wrap_model_with_monitoring(model, monitor)
# response = model.generate_content("Hello")
