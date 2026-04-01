import unittest
from unittest.mock import MagicMock, patch
from vertex_monitor import VertexMonitor, wrap_model_with_monitoring

class TestVertexMonitor(unittest.TestCase):
    @patch('google.cloud.logging.Client')
    def test_log_usage(self, mock_logging_client):
        # Setup mocks
        mock_client_instance = mock_logging_client.return_value
        mock_logger = MagicMock()
        mock_client_instance.logger.return_value = mock_logger

        # Initialize monitor
        monitor = VertexMonitor(project_id="test-project", service_name="test-service")

        # Mock usage metadata
        mock_usage = MagicMock()
        mock_usage.prompt_token_count = 100
        mock_usage.candidates_token_count = 50
        mock_usage.total_token_count = 150

        # Log usage
        monitor.log_usage(model_name="gemini-1.5-flash", usage_metadata=mock_usage)

        # Verify log_struct was called with correct payload
        expected_payload = {
            "service_name": "test-service",
            "model_name": "gemini-1.5-flash",
            "prompt_token_count": 100,
            "candidates_token_count": 50,
            "total_token_count": 150,
        }
        mock_logger.log_struct.assert_called_once_with(expected_payload, severity="INFO")

    @patch('google.cloud.logging.Client')
    def test_wrap_model(self, mock_logging_client):
        # Setup mocks
        monitor = VertexMonitor(project_id="test-project", service_name="test-service")
        monitor.log_usage = MagicMock()

        mock_model = MagicMock()
        mock_response = MagicMock()
        mock_response.usage_metadata.prompt_token_count = 10
        mock_response.usage_metadata.candidates_token_count = 5
        mock_response.usage_metadata.total_token_count = 15
        mock_model.generate_content.return_value = mock_response
        mock_model._model_name = "projects/test-project/locations/us-central1/publishers/google/models/gemini-1.5-flash"

        # Wrap model
        wrapped_model = wrap_model_with_monitoring(mock_model, monitor)

        # Call generate_content
        response = wrapped_model.generate_content("test prompt")

        # Verify log_usage was called
        monitor.log_usage.assert_called_once_with(
            model_name="gemini-1.5-flash",
            usage_metadata=response.usage_metadata
        )

if __name__ == '__main__':
    unittest.main()
