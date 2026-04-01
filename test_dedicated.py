import vertexai
from vertexai.generative_models import GenerativeModel
from vertex_monitor import VertexMonitor, wrap_model_with_monitoring
import time

def run_test(project_id: str):
    vertexai.init(project=project_id, location="us-central1")
    
    # 1. Test Shared Usage
    print("Testing Shared Usage for 'customer-portal'...")
    shared_monitor = VertexMonitor(project_id=project_id, service_name="customer-portal", is_dedicated=False)
    model_shared = wrap_model_with_monitoring(GenerativeModel("gemini-2.5-flash"), shared_monitor)
    model_shared.generate_content("What is cloud monitoring?")
    
    time.sleep(1)
    
    # 2. Test Dedicated (GSU) Usage
    print("Testing Dedicated Usage for 'marketing-api'...")
    dedicated_monitor = VertexMonitor(project_id=project_id, service_name="marketing-api", is_dedicated=True)
    model_dedicated = wrap_model_with_monitoring(GenerativeModel("gemini-2.5-flash"), dedicated_monitor)
    model_dedicated.generate_content("Explain the value of dedicated GSUs.")

    print("\nTest complete. Check the 'Shared vs Dedicated' chart on your dashboard.")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", required=True)
    args = parser.parse_args()
    run_test(args.project)
