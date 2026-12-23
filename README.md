# KubeOps Lab

**Kubernetes Monitoring & Diagnostics Platform**

KubeOps Lab is a cloud-native platform designed to monitor Kubernetes infrastructure, inspect cluster resources, and identify operational issues through a centralized web dashboard.

The project combines an Angular frontend, a FastAPI backend, Kubernetes API integration, Prometheus metrics collection, and Grafana visualization.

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
             +--------+---------+
             |                  |
             v                  v
       Kubernetes API       Prometheus
             |                  |
             v                  v
       Cluster Resources     Grafana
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
| Monitoring | Prometheus, Grafana |
| Testing | Pytest, HTTPX |
| CI | GitHub Actions |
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

## Continuous Integration

GitHub Actions runs automated validation on pushes and pull requests targeting the `main` branch.

The workflow contains two jobs:

1. **Backend tests:** installs Python dependencies and runs Pytest with Python 3.12.
2. **Frontend build:** installs Node.js 22 dependencies and builds the Angular application.

The workflow provides CI validation; Kubernetes deployment is performed separately using the deployment manifests.

## Author

**Souha Mejri**

Cloud Computing Engineering Student — ESPRIT, Tunisia

GitHub: [souha-mejri](https://github.com/souha-mejri)

Project repository: [KubeOps Lab](https://github.com/souha-mejri/KubeOps-Lab)
