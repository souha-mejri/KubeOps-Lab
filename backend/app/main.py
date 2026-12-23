from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime, timezone

from app.analyzers.diagnostic_engine import run_diagnostics

from app.services.kubernetes_service import (
    get_nodes,
    get_pods,
    get_namespaces,
    get_cluster_overview,
    get_deployments,
    get_events
)

from app.services.prometheus_service import (
    get_cpu_metrics,
    get_memory_metrics,
    get_node_metrics
)


app = FastAPI(
    title="KubeOps Lab",
    description="Kubernetes Monitoring and Diagnostic Platform",
    version="1.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200", "http://localhost:8080", "http://192.168.158.10:30081", "http://192.168.158.10:8081"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return {
        "application": "KubeOps Lab",
        "message": "Welcome to KubeOps Lab API",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "KubeOps Lab",
        "timestamp": datetime.now(timezone.utc).isoformat()
    }


@app.get("/cluster/nodes")
def cluster_nodes():
    try:
        return get_nodes()
    except Exception as error:
        raise HTTPException(
            status_code=503,
            detail=f"Unable to retrieve Kubernetes nodes: {str(error)}"
        )


@app.get("/cluster/pods")
def cluster_pods():
    try:
        return get_pods()
    except Exception as error:
        raise HTTPException(
            status_code=503,
            detail=f"Unable to retrieve Kubernetes pods: {str(error)}"
        )


@app.get("/cluster/diagnostics")
def cluster_diagnostics():
    try:
        return run_diagnostics()
    except Exception as error:
        raise HTTPException(
            status_code=503,
            detail=f"Unable to run Kubernetes diagnostics: {str(error)}"
        )


@app.get("/cluster/namespaces")
def cluster_namespaces():
    try:
        return get_namespaces()
    except Exception as error:
        raise HTTPException(
            status_code=503,
            detail=f"Unable to retrieve Kubernetes namespaces: {str(error)}"
        )


@app.get("/cluster/overview")
def cluster_overview():
    try:
        return get_cluster_overview()
    except Exception as error:
        raise HTTPException(
            status_code=503,
            detail=f"Unable to retrieve cluster overview: {str(error)}"
        )


@app.get("/cluster/deployments")
def cluster_deployments():
    try:
        return get_deployments()
    except Exception as error:
        raise HTTPException(status_code=503, detail=str(error))


@app.get("/cluster/events")
def cluster_events():
    try:
        return get_events()
    except Exception as error:
        raise HTTPException(status_code=503, detail=str(error))


# Prometheus monitoring endpoints

@app.get("/metrics/cpu")
def cpu_metrics():
    try:
        return get_cpu_metrics()
    except Exception as error:
        raise HTTPException(
            status_code=503,
            detail=f"Unable to retrieve CPU metrics: {str(error)}"
        )


@app.get("/metrics/memory")
def memory_metrics():
    try:
        return get_memory_metrics()
    except Exception as error:
        raise HTTPException(
            status_code=503,
            detail=f"Unable to retrieve memory metrics: {str(error)}"
        )


@app.get("/metrics/nodes")
def prometheus_nodes():
    try:
        return get_node_metrics()
    except Exception as error:
        raise HTTPException(
            status_code=503,
            detail=f"Unable to retrieve Prometheus node metrics: {str(error)}"
        )
