import vertexai
from vertexai.generative_models import GenerativeModel
from vertex_monitor import VertexMonitor, wrap_model_with_monitoring
import time
import random

def run_multi_service_test(project_id: str, model_id: str = "gemini-2.5-flash"):
    vertexai.init(project=project_id, location="us-central1")
    
    services = ["marketing-api", "billing-engine", "customer-portal"]
    prompts = [
        "What are the benefits of GSU?",
        "Explain cloud monitoring in one sentence.",
        "How do I optimize Vertex AI costs?",
        "Write a haiku about Python.",
        "What is the capital of France?"
    ]

    print(f"Starting 5 invocations across {len(services)} services...")

    for i in range(5):
        service_name = random.choice(services)
        prompt = prompts[i]
        
        print(f"\n[{i+1}/5] Service: {service_name} | Prompt: {prompt}")
        
        monitor = VertexMonitor(project_id=project_id, service_name=service_name)
        model = GenerativeModel(model_id)
        model = wrap_model_with_monitoring(model, monitor)
        
        try:
            response = model.generate_content(prompt)
            print(f"Success! Total Tokens: {response.usage_metadata.total_token_count}")
        except Exception as e:
            print(f"Error: {e}")
        
        time.sleep(1) # Small delay

    print("\nAll 5 invocations complete. Refresh your dashboard in 2-3 minutes!")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", required=True)
    args = parser.parse_args()
    run_multi_service_test(args.project)
