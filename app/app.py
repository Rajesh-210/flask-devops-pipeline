from flask import Flask, jsonify, render_template_string
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
import time

app = Flask(__name__)

REQUEST_COUNT = Counter('flask_request_count', 'Total request count', ['method', 'endpoint', 'status'])
REQUEST_LATENCY = Histogram('flask_request_latency_seconds', 'Request latency', ['endpoint'])

HTML = """
<!DOCTYPE html>
<html>
<head><title>Flask DevOps App</title>
<style>body{font-family:Arial,sans-serif;max-width:600px;margin:50px auto;padding:20px;background:#f5f5f5;}
.card{background:white;padding:30px;border-radius:10px;box-shadow:0 2px 10px rgba(0,0,0,0.1);}
h1{color:#1A3C6E;}ul{line-height:2;}</style></head>
<body><div class="card">
<h1>Flask DevOps App</h1>
<p>Deployed via Jenkins CI/CD + ArgoCD GitOps on AWS EKS</p>
<ul>
  <li>CI/CD: Jenkins + GitHub Webhooks</li>
  <li>Container: Docker + Amazon ECR</li>
  <li>Orchestration: Kubernetes (EKS)</li>
  <li>GitOps: ArgoCD</li>
  <li>Monitoring: Prometheus + Grafana</li>
  <li>IaC: Terraform</li>
</ul>
<p><a href="/health">Health Check</a> | <a href="/metrics">Metrics</a></p>
</div></body></html>
"""

@app.route('/')
def index():
    start = time.time()
    REQUEST_COUNT.labels(method='GET', endpoint='/', status=200).inc()
    REQUEST_LATENCY.labels(endpoint='/').observe(time.time() - start)
    return render_template_string(HTML)

@app.route('/health')
def health():
    REQUEST_COUNT.labels(method='GET', endpoint='/health', status=200).inc()
    return jsonify({"status": "healthy", "version": "1.0.0"})

@app.route('/metrics')
def metrics():
    return generate_latest(), 200, {'Content-Type': CONTENT_TYPE_LATEST}

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
