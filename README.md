# Vertex AI Per-Service Token & GSU Monitor

A complete, production-ready solution for monitoring Google Cloud Vertex AI token usage across different services, models, and usage types (Shared vs. Dedicated/GSU). 

This solution uses a lightweight Python interceptor to capture token metadata directly from the Vertex AI SDK, logs it to Cloud Logging, and visualizes it in Cloud Monitoring using advanced PromQL queries.

## Features
- **Per-Service Attribution**: Track token usage by specific microservices, applications, or business units.
- **Model Tracking**: Automatically splits usage by model version (e.g., `gemini-2.5-flash`, `gemini-1.5-pro`).
- **GSU vs Shared Monitoring**: Explicitly track which requests are using your provisioned GenAI Scale Units (GSUs) versus pay-as-you-go shared capacity.
- **Multi-Region Support**: Captures invocations globally across any GCP region.
- **Zero-Maintenance Dashboard**: A pre-configured Google Cloud Monitoring dashboard built entirely on robust PromQL queries, featuring synchronized dynamic time ranges and continuous rolling 1-hour sums.

---

## 🚀 Quick Start Guide

### 1. Install Dependencies
Ensure you have the required Google Cloud libraries installed:
```bash
pip install -r requirements.txt
```

### 2. Create the Log-based Metrics
Run the setup script to automatically create the required Google Cloud Logging Distribution metrics in your project:
```bash
python3 setup_metrics.py --project YOUR_PROJECT_ID
```
*Note: This script uses the `gcloud` CLI under the hood. Ensure you are authenticated (`gcloud auth login`) and have the necessary IAM permissions to create log metrics.*

### 3. Import the Dashboard
You can import the pre-configured `dashboard.json` directly into your Google Cloud project using the CLI:
```bash
gcloud monitoring dashboards create --config-from-file=dashboard.json --project YOUR_PROJECT_ID
```
Alternatively, you can go to **Monitoring > Dashboards** in the Cloud Console, click **Create Dashboard**, open the **JSON Editor**, and paste the contents of `dashboard.json`.

---

## 🛠️ Developer Integration

Integrating the monitor into your existing Python applications requires minimal code changes.

### Initialization
Import the `VertexMonitor` and `wrap_model_with_monitoring` utilities.

```python
import vertexai
from vertexai.generative_models import GenerativeModel
from vertex_monitor import VertexMonitor, wrap_model_with_monitoring

# Initialize Vertex AI
vertexai.init(project="your-project-id", location="us-central1")

# Create the Monitor
# is_dedicated=True indicates you are using Provisioned Throughput (GSUs)
monitor = VertexMonitor(
    project_id="your-project-id", 
    service_name="my-cool-app-v1",
    is_dedicated=False
)

# Wrap your GenerativeModel
model = GenerativeModel("gemini-2.5-flash")
model = wrap_model_with_monitoring(model, monitor)

# Use the model exactly as normal
response = model.generate_content("Hello Vertex AI!")
# The wrapper automatically logs the token metadata in the background!
```

### Environment Variables
For convenience, `VertexMonitor` can automatically read configuration from your environment:
- `GOOGLE_CLOUD_PROJECT`
- `SERVICE_NAME`

```python
# If environment variables are set, initialization is as simple as:
monitor = VertexMonitor()
```

---

## 📊 Understanding the Dashboard

The dashboard utilizes **PromQL** to aggregate data accurately across any selected time window.

1. **Top Charts (1-Minute Rate)**: The three charts at the top display a stacked area/bar view of token consumption, aggregated into 1-minute blocks. This allows you to identify specific spikes in traffic by Service, Model, or Usage Type.
2. **Service Breakdown Table (Rolling 1h Sum)**: This table always displays the cumulative sum of all tokens consumed in the trailing 60 minutes. It groups the data by `service`, `usage_type`, and `model`, ensuring you always have a non-empty, reliable snapshot of recent usage.
3. **Recent Usage Logs**: A raw logs panel at the bottom lets you drill down into individual invocations if you need to debug a specific request.

---

## Testing Utilities included
- `actual_invocation.py`: A simple script to run a single test invocation against Vertex AI.
- `multi_service_test.py`: Generates simulated load across fake services to populate your dashboard charts.
- `test_dedicated.py`: Explicitly tests the `is_dedicated` flag to populate the Shared vs Dedicated usage split.
