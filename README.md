<div align="center">

# ☸️ KubeOps Lab

**Kubernetes Monitoring and Management Platform**

Visibility into a multi-node Kubernetes cluster through a web dashboard and a REST API.

![Kubernetes](https://img.shields.io/badge/Kubernetes-v1.34.13-326CE5?style=for-the-badge&logo=kubernetes&logoColor=white)
![Angular](https://img.shields.io/badge/Angular-21-DD0031?style=for-the-badge&logo=angular&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-Python_3.12-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Containers-2496ED?style=for-the-badge&logo=docker&logoColor=white)
![Trivy](https://img.shields.io/badge/Trivy-Security-1904DA?style=for-the-badge&logo=aqua&logoColor=white)

[Overview](#-overview) •
[Architecture](#-architecture) •
[Features](#-features) •
[API](#-backend-api) •
[Security](#-security) •
[Monitoring](#-monitoring) •
[Access](#-access)

</div>

---

## 🔭 Overview

KubeOps Lab is a cloud-native platform that provides a centralized interface to monitor and inspect Kubernetes cluster resources. It puts Cloud, DevOps, Kubernetes administration and DevSecOps concepts into practice through a hands-on project.

| 🖥️ Dashboard | ⚙️ API | ☸️ Cluster | 📊 Observability | 🔐 Security |
|:---:|:---:|:---:|:---:|:---:|
| Angular | FastAPI | 1 control plane<br>2 workers | Prometheus<br>Grafana | RBAC<br>Trivy |

## 🏗 Architecture

```mermaid
flowchart TD
    U([👤 User]) --> F["Angular Dashboard<br/>NodePort 30081"]
    F --> B["FastAPI Backend<br/>NodePort 30080"]
    B -->|ServiceAccount + RBAC| K{{Kubernetes API}}

    subgraph Cluster["☸️ Kubernetes Cluster"]
        K --- M["master<br/>Control Plane"]
        K --- W1["worker1"]
        K --- W2["worker2"]
    end
```

| Component | Responsibility |
|---|---|
| **Angular** | User interface and dashboard |
| **FastAPI** | REST API and cluster data collection |
| **Kubernetes API** | Cluster resource management and information |
| **RBAC** | Controls backend permissions |
| **Prometheus** | Metrics collection |
| **Grafana** | Metrics visualization |
| **Trivy** | Vulnerability and secret scanning |
| **GitHub Actions** | Automated CI checks |

## 🖧 Infrastructure

The project runs in a virtualized environment using **VMware** and **Ubuntu Server**.

| Node | Role | IP address |
|---|---|---|
| `master` | Control Plane | `192.168.158.10` |
| `worker1` | Worker Node | `192.168.158.11` |
| `worker2` | Worker Node | `192.168.158.12` |

| Layer | Version |
|---|---|
| Operating system | Ubuntu Server 24.04.5 LTS |
| Kubernetes | v1.34.13 |
| Container runtime | containerd v2.4.3 |
| Network interface (CNI) | Calico v3.32.1 |
| Pod network | `10.244.0.0/16` |

## ✨ Features

The Angular interface has dedicated pages for **Overview, Nodes, Pods, Deployments, Diagnostics and Events**.

| Area | Capabilities |
|---|---|
| 🌐 **Cluster overview** | Cluster health, node readiness, pod and namespace counts |
| 🖥️ **Nodes** | Status, roles, CPU and memory usage, node inspection |
| 📦 **Pods** | Listing across namespaces, status, restarts, unhealthy or pending workloads |
| 🚀 **Deployments** | Deployment status and replica information |
| 🩺 **Diagnostics & events** | Kubernetes events, warnings, diagnostic information |

## 🧰 Tech Stack

| Category | Technologies |
|---|---|
| Frontend | Angular 21, TypeScript |
| Backend | Python 3.12, FastAPI |
| Containers | Docker |
| Orchestration | Kubernetes, containerd, Calico |
| Monitoring | Prometheus, Grafana |
| Package management | Helm |
| Infrastructure | VMware, OpenStack |
| Automation | Ansible |
| CI/CD | GitHub Actions |
| Security | Trivy, Kubernetes RBAC |
| Version control | Git, GitHub |

## 📁 Project Structure

```text
KubeOps-Lab/
├── .github/
│   └── workflows/
│       └── ci.yml
├── backend/
│   ├── Dockerfile
│   └── application source files
├── frontend/
│   └── kubeops-dashboard/
│       ├── Dockerfile
│       ├── nginx configuration
│       └── Angular application
├── docs/
│   └── screenshots/
│       ├── trivy-filesystem-scan.png
│       └── trivy-vulnerabilities.png
└── README.md
```

## 🐳 Containerization & Deployment

| Application | Image | NodePort | Build |
|---|---|:---:|---|
| Backend | `souhamjr/kubeops-backend:v5` | `30080` | Python 3.12 Slim, Uvicorn |
| Frontend | `souhamjr/kubeops-frontend:v2` | `30081` | Multi-stage: Node.js build, Nginx runtime |

The multi-stage build separates build dependencies from the production web server.

The backend talks to the Kubernetes API with the **Kubernetes Python client**, using a dedicated ServiceAccount. The frontend reaches the backend through its exposed service endpoint.

Kubernetes provides pod scheduling across workers, deployment management, service discovery and networking, scaling and recovery, and centralized workload management.

## 🔌 Backend API

| Method | Endpoint | Description |
|:---:|---|---|
| `GET` | `/health` | Backend health check |
| `GET` | `/cluster/overview` | Cluster overview |
| `GET` | `/cluster/nodes` | Cluster nodes |
| `GET` | `/cluster/pods` | Pods |
| `GET` | `/cluster/namespaces` | Namespaces |
| `GET` | `/cluster/deployments` | Deployments |
| `GET` | `/cluster/events` | Cluster events |
| `GET` | `/cluster/diagnostics` | Diagnostic information |
| `GET` | `/metrics/cpu` | CPU metrics |
| `GET` | `/metrics/memory` | Memory metrics |
| `GET` | `/metrics/nodes` | Node metrics |

```bash
# Check backend health
curl http://192.168.158.10:30080/health

# Retrieve cluster nodes
curl http://192.168.158.10:30080/cluster/nodes
```

## 🔐 Security

### RBAC: least privilege

The backend runs with a dedicated ServiceAccount, `kubeops-monitor`, with **read access** to selected resources: Nodes, Pods, Namespaces, Events and Deployments.

Application-level **CORS** configuration controls which frontend origins can communicate with the API.

### DevSecOps with Trivy

[Trivy](https://github.com/aquasecurity/trivy), by Aqua Security, is used for:

- **Container image scanning**: vulnerabilities in images
- **Filesystem scanning**: project files and dependencies
- **Secret scanning**: exposed credentials
- **Severity filtering**: HIGH and CRITICAL findings

```bash
# Scan a Docker image
sudo trivy image --severity HIGH,CRITICAL python:3.12-alpine

# Scan the project filesystem
trivy fs --scanners vuln,secret .

# Keep only HIGH and CRITICAL findings
trivy fs --scanners vuln,secret --severity HIGH,CRITICAL .
```

> [!NOTE]
> The recorded scan of `python:3.12-alpine` identified **22 vulnerabilities, including 16 HIGH severity findings**. This is a snapshot: results may change as the image and vulnerability database are updated.

<details>
<summary><b>📸 View scan screenshots</b></summary>
<br>

**Filesystem scan**

![Trivy Filesystem Scan](docs/screenshots/trivy-filesystem-scan.png)

**Docker image vulnerability scan**

![Trivy Vulnerability Scan](docs/screenshots/trivy-vulnerabilities.png)

</details>

## 📊 Monitoring

| Tool | Role |
|---|---|
| **Prometheus** | Deployed via the `kube-prometheus-stack` Helm chart, collects cluster metrics |
| **Grafana** | Dashboards for visualizing monitoring information |
| **Node Exporter** | Exposes host-level metrics from the nodes |

Observed metrics: CPU utilization, memory utilization, node metrics and cluster resource usage.

## ✅ CI & Testing

**GitHub Actions** ([`.github/workflows/ci.yml`](.github/workflows/ci.yml)) runs automated application checks and Trivy security scanning, to detect issues before changes are integrated.

The recorded backend test suite includes **13 passing tests**. Validation also covers:

- Backend health endpoint
- Node and pod retrieval
- Frontend/backend connectivity
- RBAC permissions
- Container startup
- Trivy filesystem and image scanning

## 🌍 Access

With the cluster running:

| Component | URL |
|---|---|
| Angular Dashboard | `http://192.168.158.10:30081` |
| FastAPI Backend | `http://192.168.158.10:30080` |
| API documentation | `http://192.168.158.10:30080/docs` |

> [!IMPORTANT]
> These addresses belong to the local lab network. They are not public internet endpoints.

## 🗺 Roadmap

- [ ] Additional DevSecOps checks in the CI pipeline
- [ ] Automated security reports
- [ ] Better monitoring dashboards and alerting
- [ ] More Kubernetes diagnostic capabilities
- [ ] Infrastructure provisioning automation
- [ ] Enhanced deployment automation

---

<div align="center">

**Souha Mejri**<br>
Computer Engineering Student, Cloud Computing · ESPRIT, Tunisia

[![GitHub](https://img.shields.io/badge/GitHub-souha--mejri-181717?style=flat-square&logo=github)](https://github.com/souha-mejri)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-Souha_Mejri-0A66C2?style=flat-square)](https://www.linkedin.com/in/souha-mejri/)

</div>
