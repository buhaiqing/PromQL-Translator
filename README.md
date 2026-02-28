# Prometheus Alert Rule Translator

A natural language to Prometheus Query Language (Text-to-PromQL) translator built with FastAPI and DashScope (AlibabaCloud).

## Overview

This service translates human-readable alert descriptions into valid PromQL expressions. For example:

**Input (Natural Language):**
```
Alert when CPU usage is above 80%
```

**Output (PromQL):**
```
100 - (avg by(instance) (rate(node_cpu_seconds_total{mode="idle"}[5m])) * 100) > 80
```

## Features

- Natural language to PromQL translation (DashScope qwen-plus model)
- FastAPI-based REST API for easy integration
- Support for additional context and metric names
- Error handling and validation
- CORS enabled for web integration

## Prerequisites

- Python 3.10+
- DashScope API key (Alibaba Cloud DashScope platform)

## Installation

```bash
# Clone or copy this directory
cd /Users/bohaiqing/opensource/git/PromQL-Translator

# Install dependencies
pip install -e .

# Or install directly with pip
pip install fastapi uvicorn openai pydantic python-dotenv
```

## Configuration

Create a `.env` file from the example:

```bash
cp .env.example .env

# Edit .env with your DashScope API key
OPENAI_API_KEY=sk-your-dashscope-api-key-here
OPENAI_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
OPENAI_MODEL=qwen-long
HOST=0.0.0.0
PORT=8000
DEBUG=false
```

## Usage

### Start the Server

```bash
# Using uvicorn directly
uvicorn app.main:app --host 0.0.0.0 --port 8000

# Or using the installed package
translate-alert
```

### API Endpoints

#### 1. Root Endpoint
```bash
curl http://localhost:8000/
```

Response:
```json
{
  "name": "Prometheus Alert Rule Translator",
  "version": "0.1.0",
  "description": "Translate natural language to PromQL"
}
```

#### 2. Health Check
```bash
curl http://localhost:8000/health
```

Response:
```json
{"status": "healthy"}
```

#### 3. Translate Alert

```bash
curl -X POST http://localhost:8000/translate \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Alert when CPU usage is above 80%",
    "metric_name": "node_cpu_usage",
    "additional_context": "Use node_exporter metrics"
  }'
```

Response:
```json
{
  "success": true,
  "promql": "100 - (avg by(instance) (rate(node_cpu_seconds_total{mode=\"idle\"}[5m])) * 100) > 80",
  "natural_language": "Alert when CPU usage is above 80%",
  "error": null
}
```

## Examples

### Example 1: Memory Alert
**Input:**
```json
{
  "text": "Memory usage exceeds 90%"
}
```

**Output:**
```
(1 - (node_memory_MemAvailable_bytes / node_memory_MemTotal_bytes)) * 100 > 90
```

### Example 2: Error Rate Alert
**Input:**
```json
{
  "text": "High error rate above 5% in the last 5 minutes"
}
```

**Output:**
```
(sum by(job) (rate(http_requests_total{status=~"5.."}[5m])) / sum by(job) (rate(http_requests_total[5m]))) * 100 > 5
```

### Example 3: Service Down
**Input:**
```json
{
  "text": "Service is down"
}
```

**Output:**
```
up{job=~".*"} == 0
```

### Example 4: Disk Usage
**Input:**
```json
{
  "text": "Disk usage above 85%"
}
```

**Output:**
```
(1 - (node_filesystem_avail_bytes / node_filesystem_size_bytes)) * 100 > 85
```

## Development

### Running Tests

```bash
# Run tests
pytest
```

### Code Style

This project follows PEP 8 style guidelines. Run linting:

```bash
pylint app/
```

## Project Structure

```
PromQL-Translator/
├── app/
│   ├── __init__.py
│   ├── main.py          # FastAPI application and endpoints
│   ├── models.py        # Pydantic data models
│   └── translator.py    # Core translation logic (DashScope)
├── pyproject.toml       # Project dependencies
├── .env.example         # Environment variable template (DashScope configured)
├── .gitignore           # Git ignore patterns
└── README.md            # This file
```

## License

MIT License
