import time
import random
from vertex_monitor import VertexMonitor

def simulate_usage(project_id: str):
    print(f"Starting simulation for project: {project_id}")
    
    # Simulate two different services
    services = ["chatbot-frontend", "data-processor-backend"]
    models = ["gemini-1.5-flash", "gemini-1.5-pro"]
    
    # Create monitors for each service
    monitors = {name: VertexMonitor(project_id=project_id, service_name=name) for name in services}

    print("Sending simulated usage logs...")
    for _ in range(10):  # Send 10 simulated requests
        service_name = random.choice(services)
        model_name = random.choice(models)
        monitor = monitors[service_name]
        
        # Create a mock usage metadata object
        class MockUsage:
            def __init__(self):
                self.prompt_token_count = random.randint(100, 1000)
                self.candidates_token_count = random.randint(50, 500)
                self.total_token_count = self.prompt_token_count + self.candidates_token_count

        usage = MockUsage()
        
        print(f"Logging: Service={service_name}, Model={model_name}, Tokens={usage.total_token_count}")
        monitor.log_usage(model_name=model_name, usage_metadata=usage)
        
        time.sleep(1)  # Space them out slightly

    print("\nSimulation complete! Check your Cloud Monitoring dashboard in a few minutes.")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", required=True, help="GCP Project ID")
    args = parser.parse_args()
    simulate_usage(args.project)
