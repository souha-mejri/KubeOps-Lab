# KubeOps Lab

**Kubernetes Monitoring & Diagnostics Platform**

KubeOps Lab is a cloud-native platform designed to monitor Kubernetes infrastructure, inspect cluster resources, and identify operational issues through a centralized web dashboard.

The project combines an Angular frontend, a FastAPI backend, Kubernetes API integration, Prometheus metrics collection, Grafana visualization, and security scanning with Trivy.

---

## Architecture

```text
                       User
                         |
                         v
                Angular Dashboard
                   NodePort 30081
                         |
                         v
                  FastAPI Backend
                   NodePort 30080
                         |
              +----------+----------+
              |                     |
              v                     v
        Kubernetes API          Prometheus
              |                     |
              v                     v
        Cluster Resources        Grafana
          - Nodes
          - Pods
          - Deployments
          - Namespaces
          - Events
```

## Infrastructure

The Kubernetes cluster is deployed on three Ubuntu virtual machines using VMware Workstation.

| Node | Role | IP address |
|---|---|---|
| master | Control plane | 192.168.158.10 |
| worker1 | Worker | 192.168.158.11 |
| worker2 | Worker | 192.168.158.12 |

| Component | Version |
|---|---|
| Ubuntu | 24.04.5 LTS |
| Kubernetes | v1.34.13 |
| containerd | v2.4.3 |
| Calico | v3.32.1 |
| Pod CIDR | 10.244.0.0/16 |

## Features

- **Cluster Overview:** centralized view of Kubernetes cluster health.
- **Nodes Monitoring:** inspect node status, IP addresses, and Kubernetes versions.
- **Pods Monitoring:** list pods and track their status and restarts.
- **Deployments Monitoring:** inspect deployment availability and health.
- **Diagnostics:** detect cluster issues and generate diagnostic findings.
- **Events:** inspect Kubernetes events and warnings.
- **Metrics:** retrieve CPU and memory metrics through Prometheus.
- **Visualization:** monitor infrastructure metrics with Grafana.

## Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | Angular, TypeScript, HTML, CSS |
| Backend | Python 3.12, FastAPI |
| Containers | Docker |
| Orchestration | Kubernetes, containerd |
| Networking | Calico, Kubernetes Services, NodePort |
| Monitoring | Prometheus, Grafana, Node Exporter |
| Security Scanning | Trivy |
| Testing | Pytest, HTTPX |
| CI/CD | GitHub Actions |
| Version Control | Git, GitHub |

## Project Structure

```text
KubeOps-Lab/
├── backend/
│   ├── app/
│   ├── tests/
│   ├── Dockerfile
│   ├── backend-deployment.yaml
│   ├── backend-service.yaml
│   ├── monitoring-values.yaml
│   ├── requirements.txt
│   └── requirements-dev.txt
├── frontend/
│   ├── kubeops-dashboard/
│   │   ├── src/
│   │   ├── Dockerfile
│   │   └── nginx.conf
│   ├── frontend-deployment.yaml
│   └── frontend-service.yaml
├── kubernetes/
│   └── rbac.yaml
├── docs/
│   └── screenshots/
│       ├── trivy-image-scan.png
│       ├── trivy-filesystem-scan.png
│       └── github-actions-security.png
├── .github/
│   └── workflows/
│       └── ci.yml
└── README.md
```

## Deployment

### Prerequisites

- A running Kubernetes cluster.
- kubectl configured to access the cluster.
- Access to Docker Hub to pull the project images.

### 1. Clone the repository

```bash
git clone https://github.com/souha-mejri/KubeOps-Lab.git
cd KubeOps-Lab
```

### 2. Verify the cluster

```bash
kubectl get nodes -o wide
```

### 3. Apply RBAC configuration

```bash
kubectl apply -f kubernetes/rbac.yaml
```

### 4. Deploy the backend

```bash
kubectl apply -f backend/backend-deployment.yaml
kubectl apply -f backend/backend-service.yaml
```

### 5. Deploy the frontend

```bash
kubectl apply -f frontend/frontend-deployment.yaml
kubectl apply -f frontend/frontend-service.yaml
```

### 6. Verify the deployment

```bash
kubectl get deployments -n kubeops-lab
kubectl get pods -n kubeops-lab -o wide
kubectl get services -n kubeops-lab
kubectl get pods -n monitoring
```

## Access the Platform

| Component | URL |
|---|---|
| Angular Dashboard | http://192.168.158.10:30081 |
| FastAPI Backend | http://192.168.158.10:30080 |
| FastAPI Swagger Documentation | http://192.168.158.10:30080/docs |
| Prometheus | http://192.168.158.10:9090 |
| Grafana | http://192.168.158.10:3000 |

These IP addresses are specific to the local VMware lab environment.

## Backend API

| Endpoint | Description |
|---|---|
| `/health` | Backend health check |
| `/cluster/nodes` | Kubernetes node information |
| `/cluster/pods` | Pod information |
| `/cluster/overview` | Cluster overview |
| `/cluster/deployments` | Deployment status |
| `/cluster/namespaces` | Namespace information |
| `/cluster/events` | Kubernetes events |
| `/cluster/diagnostics` | Cluster diagnostics |
| `/metrics/nodes` | Node metrics |
| `/metrics/cpu` | CPU metrics |
| `/metrics/memory` | Memory metrics |

## Security and RBAC

KubeOps Lab uses Kubernetes Role-Based Access Control (RBAC) to restrict backend access to cluster resources.

- Dedicated ServiceAccount: `kubeops-monitor`.
- ClusterRole: `kubeops-monitor-role`.
- ClusterRoleBinding: `kubeops-monitor-binding`.
- Read-only permissions: `get`, `list`, and `watch`.
- Authorized resources: nodes, pods, namespaces, events, and deployments.

This follows the principle of least privilege and avoids granting cluster-admin permissions to the application.

## Monitoring and Observability

- Prometheus collects infrastructure metrics.
- Grafana provides monitoring dashboards and visualization.
- kube-state-metrics exposes Kubernetes object state metrics.
- Node Exporter provides node-level metrics.
- Prometheus retention is configured for 3 days in the monitoring values file.
- Resource requests and limits are configured for monitoring components.

`backend/monitoring-values.yaml` contains Helm values for the monitoring stack. It is a configuration file for Helm, not a standalone Kubernetes manifest.

## Testing

The backend is tested with Pytest and HTTPX.

Run the backend tests locally:

```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements-dev.txt
pytest -v
```

## Container and Dependency Security Scanning

KubeOps Lab integrates **Trivy**, an open-source security scanner developed by Aqua Security, to identify vulnerabilities and potentially exposed secrets.

### Security Checks

Trivy supports the following security checks in the project:

- **Container Image Scanning:** identifies known vulnerabilities in Docker images.
- **Filesystem Scanning:** checks project files and dependencies for known vulnerabilities.
- **Secret Scanning:** detects potentially exposed credentials and sensitive information.
- **Severity Filtering:** focuses on HIGH and CRITICAL findings.

### Local Security Scanning

Install Trivy following the official documentation:

https://trivy.dev/latest/getting-started/installation/

#### 1. Scan a Docker image

```bash
sudo trivy image --severity HIGH,CRITICAL python:3.12-alpine
```

#### 2. Scan the project filesystem

```bash
trivy fs --scanners vuln,secret .
```

#### 3. Focus on HIGH and CRITICAL findings

```bash
trivy fs --scanners vuln,secret --severity HIGH,CRITICAL .
```

### CI/CD Security Integration

Trivy is integrated into the GitHub Actions workflow to automate security checks.

The security scanning stage helps identify vulnerabilities and exposed secrets during development.

The configured scanner and severity thresholds determine which findings are reported and whether the pipeline fails.

### Security Scan Screenshots

#### Docker Image Vulnerability Scan

![Trivy Image Scan](docs/screenshots/trivy-image-scan.png)

#### Filesystem and Secret Scanning

![Trivy Filesystem Scan](docs/screenshots/trivy-filesystem-scan.png)

#### GitHub Actions Security Pipeline

![GitHub Actions Security Scan](docs/screenshots/github-actions-security.png)

## Continuous Integration

GitHub Actions runs automated validation on pushes and pull requests targeting the `main` branch.

The workflow includes the following jobs:

1. **Backend Tests:** installs Python dependencies and runs Pytest with Python 3.12.
2. **Frontend Build:** installs Node.js 22 dependencies and builds the Angular application.
3. **Security Scanning:** integrates Trivy to identify vulnerabilities and potentially exposed secrets.

The workflow provides CI validation; Kubernetes deployment is performed separately using the deployment manifests.

## Author

**Souha Mejri**

Cloud Computing Engineering Student — ESPRIT, Tunisia

GitHub: [souha-mejri](https://github.com/souha-mejri)

Project repository: [KubeOps Lab](https://github.com/souha-mejri/KubeOps-Lab)
