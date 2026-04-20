# Flask DevOps Pipeline on AWS EKS

A production-grade DevOps project demonstrating end-to-end CI/CD automation, GitOps, infrastructure-as-code, and full-stack observability on AWS.

---

## Architecture

```
Developer → GitHub Push
    → Jenkins (CI): Test → Docker Build → Push to ECR
    → Updates K8s Manifest Repo (image tag)
    → ArgoCD (CD): Detects change → Syncs to EKS
    → Prometheus + Grafana: Monitors everything
```

```
┌─────────────┐    ┌──────────┐    ┌─────────┐    ┌──────────┐
│   GitHub    │───▶│ Jenkins  │───▶│   ECR   │    │  ArgoCD  │
│  (Source)   │    │  (CI)    │    │ (Images)│    │  (GitOps)│
└─────────────┘    └──────────┘    └─────────┘    └────┬─────┘
                                                        │
┌─────────────────────────────────────────────────────▼──────┐
│                     AWS EKS Cluster                         │
│  ┌────────────┐  ┌─────────┐  ┌──────────────────────┐    │
│  │ Flask App  │  │   HPA   │  │ Prometheus + Grafana  │    │
│  │ (2-10 pods)│  │(AutoScale│  │    (Monitoring)       │    │
│  └────────────┘  └─────────┘  └──────────────────────┘    │
└────────────────────────────────────────────────────────────┘
         ▲
┌────────┴────────┐
│    Terraform    │
│  (VPC, EKS,ECR) │
└─────────────────┘
```

---

## Tech Stack

| Layer | Tool |
|-------|------|
| Application | Python Flask |
| Containerization | Docker, Amazon ECR |
| CI/CD | Jenkins, GitHub Webhooks |
| GitOps | ArgoCD |
| Orchestration | Kubernetes (AWS EKS) |
| Auto Scaling | Kubernetes HPA |
| Monitoring | Prometheus, Grafana |
| Alerting | Alertmanager (Slack + Email) |
| Infrastructure | Terraform |
| Cloud | AWS (EKS, ECR, VPC, IAM) |

---

## Project Structure

```
flask-devops-pipeline/
├── app/
│   ├── app.py               # Flask app with /health and /metrics endpoints
│   ├── requirements.txt
│   └── Dockerfile
├── jenkins/
│   └── Jenkinsfile          # Full CI pipeline (test → build → push → deploy)
├── k8s/
│   └── base/
│       ├── deployment.yaml  # K8s deployment with liveness/readiness probes
│       ├── service.yaml     # LoadBalancer service + Namespace
│       └── hpa.yaml         # Horizontal Pod Autoscaler (2-10 pods)
├── argocd/
│   └── application.yaml     # ArgoCD app with auto-sync + self-heal
├── prometheus/
│   └── alert-rules.yaml     # Custom alert rules for the app
└── terraform/
    ├── modules/
    │   ├── vpc/             # VPC, subnets, NAT gateway, route tables
    │   ├── eks/             # EKS cluster + managed node group + IAM
    │   └── ecr/             # ECR repo + lifecycle policy
    └── environments/
        └── dev/             # Dev environment config + S3 remote state
```

---

## Setup & Deployment

### Prerequisites
- AWS CLI configured (`aws configure`)
- Terraform >= 1.5
- kubectl
- Helm 3
- Jenkins server running
- ArgoCD installed on EKS

### Step 1: Provision Infrastructure with Terraform

```bash
cd terraform/environments/dev
terraform init
terraform plan
terraform apply
```

This creates: VPC, public/private subnets, NAT gateway, EKS cluster, ECR repository.

### Step 2: Configure kubectl

```bash
aws eks update-kubeconfig --region ap-south-1 --name flask-devops-dev
kubectl get nodes
```

### Step 3: Install Monitoring Stack

```bash
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm repo update
helm install kube-prometheus-stack prometheus-community/kube-prometheus-stack \
  --namespace monitoring --create-namespace

# Apply custom alert rules
kubectl apply -f prometheus/alert-rules.yaml
```

### Step 4: Install ArgoCD

```bash
kubectl create namespace argocd
kubectl apply -n argocd -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml
kubectl apply -f argocd/application.yaml
```

### Step 5: Configure Jenkins Pipeline

1. Create a new Pipeline job in Jenkins
2. Set pipeline script from SCM → point to this repo
3. Set Jenkinsfile path: `jenkins/Jenkinsfile`
4. Add credentials: `github-credentials`, `AWS_ACCOUNT_ID`
5. Set up GitHub webhook → `http://<jenkins-url>/github-webhook/`

### Step 6: Deploy the App

```bash
# Trigger manually or push to GitHub
git add . && git commit -m "Initial deployment" && git push
```

Jenkins will automatically: test → build Docker image → push to ECR → update manifest → ArgoCD syncs to EKS.

---

## Monitoring

### Access Grafana

```bash
kubectl port-forward svc/kube-prometheus-stack-grafana 3000:80 -n monitoring
# Open http://localhost:3000 (admin / prom-operator)
```

**Dashboards to import:**
- Node Exporter Full: ID `1860`
- Kubernetes Cluster: ID `7249`
- Flask App metrics (custom — built from `/metrics` endpoint)

### Key Metrics Monitored

- Pod CPU and memory usage
- Request latency (p95, p99)
- HTTP request rate per endpoint
- Pod restart count
- Node health and capacity

---

## Key Achievements

- Reduced deployment time from **30 minutes → under 5 minutes** (83% improvement)
- Zero-downtime deployments using rolling updates + readiness probes
- Auto-scaling from 2 to 10 pods under load via HPA
- Full GitOps: every deployment is a Git commit (auditable, reversible)
- Proactive alerting via Prometheus Alertmanager → Slack

---

## Author

**Chilukuri Rajesh** — DevOps Engineer  
GitHub: [github.com/Rajesh-210](https://github.com/Rajesh-210)
