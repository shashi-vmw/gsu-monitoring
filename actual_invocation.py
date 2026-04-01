import vertexai
from vertexai.generative_models import GenerativeModel
from vertex_monitor import VertexMonitor, wrap_model_with_monitoring
import os

def run_actual_test(project_id: str, model_id: str = "gemini-2.0-flash-001"):
    print(f"Initializing Vertex AI for project: {project_id}")
    vertexai.init(project=project_id, location="us-central1")
    
    # Initialize our monitor for this specific service
    monitor = VertexMonitor(project_id=project_id, service_name="live-test-service")
    
    # Initialize the model
    print(f"Loading model: {model_id}")
    model = GenerativeModel(model_id)
    
    # Wrap the model with our monitoring logic
    model = wrap_model_with_monitoring(model, monitor)
    
    # Perform a real invocation
    prompt = "Write a short poem about cloud monitoring and GSUs."
    print(f"Sending prompt: {prompt}")
    
    try:
        response = model.generate_content(prompt)
        print("\n--- Response ---")
        print(response.text)
        print("----------------\n")
        
        print("Usage Metadata captured by wrapper:")
        print(f"Prompt Tokens: {response.usage_metadata.prompt_token_count}")
        print(f"Candidates Tokens: {response.usage_metadata.candidates_token_count}")
        print(f"Total Tokens: {response.usage_metadata.total_token_count}")
        
        print("\nCheck your dashboard! The 'live-test-service' should appear in the charts shortly.")
        
    except Exception as e:
        print(f"Error during invocation: {e}")
        if "404" in str(e):
            print("Tip: If the model name is incorrect or not available in us-central1, try 'gemini-1.5-flash'.")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", required=True, help="GCP Project ID")
    parser.add_argument("--model", default="gemini-2.0-flash-001", help="Model ID")
    args = parser.parse_args()
    
    run_actual_test(args.project, args.model)
