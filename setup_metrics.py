import subprocess
import json

def create_log_based_metric_gcloud(project_id: str, metric_id: str, description: str, field: str):
    config = {
        "name": metric_id,
        "description": description,
        "filter": f'logName="projects/{project_id}/logs/vertex-usage-monitor" {field}:*',
        "metricDescriptor": {
            "metricKind": "DELTA",
            "valueType": "DISTRIBUTION",
            "unit": "1",
            "labels": [
                {"key": "service", "valueType": "STRING", "description": "Service name"},
                {"key": "model", "valueType": "STRING", "description": "Model name"},
                {"key": "usage_type", "valueType": "STRING", "description": "Shared vs Dedicated"}
            ]
        },
        "valueExtractor": f'EXTRACT({field})',
        "labelExtractors": {
            "service": "EXTRACT(jsonPayload.service_name)",
            "model": "EXTRACT(jsonPayload.model_name)",
            "usage_type": "EXTRACT(jsonPayload.usage_type)"
        },
        "bucketOptions": {
            "explicitBuckets": {
                "bounds": [0, 10, 100, 500, 1000, 2000, 4000, 8000, 16000, 32000, 64000, 128000]
            }
        }
    }

    config_file = f"{metric_id}_config.json"
    with open(config_file, "w") as f:
        json.dump(config, f)

    subprocess.run(["gcloud", "logging", "metrics", "delete", metric_id, "--project", project_id, "--quiet"], capture_output=True)

    result = subprocess.run([
        "gcloud", "logging", "metrics", "create", metric_id,
        "--config-from-file", config_file,
        "--project", project_id
    ], capture_output=True, text=True)

    if result.returncode == 0:
        print(f"Successfully updated metric: {metric_id}")
    else:
        print(f"Failed to update metric {metric_id}: {result.stderr}")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", required=True)
    args = parser.parse_args()
    
    metrics = [
        ("vertex_tokens_total", "Total token usage for Vertex AI per service", "jsonPayload.total_token_count"),
        ("vertex_tokens_prompt", "Prompt token usage for Vertex AI per service", "jsonPayload.prompt_token_count"),
        ("vertex_tokens_candidates", "Candidates token usage for Vertex AI per service", "jsonPayload.candidates_token_count")
    ]
    
    for mid, desc, fld in metrics:
        create_log_based_metric_gcloud(args.project, mid, desc, fld)
