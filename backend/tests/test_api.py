
from unittest.mock import patch

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def mock_nodes():
    return {
        "total_nodes": 3,
        "ready_nodes": 3,
        "nodes": [
            {"name": "master", "status": "Ready"},
            {"name": "worker1", "status": "Ready"},
            {"name": "worker2", "status": "Ready"}
        ]
    }


def mock_pods():
    return {
        "total_pods": 2,
        "running": 2,
        "pending": 0,
        "failed": 0,
        "pods_with_restarts": 0,
        "pods": [
            {
                "name": "pod-1",
                "namespace": "default",
                "status": "Running",
                "issues": [],
                "restart_count": 0
            },
            {
                "name": "pod-2",
                "namespace": "default",
                "status": "Running",
                "issues": [],
                "restart_count": 0
            }
        ]
    }


def mock_namespaces():
    return {
        "total_namespaces": 2,
        "active_namespaces": 2,
        "namespaces": [
            {"name": "default", "status": "Active"},
            {"name": "kube-system", "status": "Active"}
        ]
    }


def mock_deployments():
    return {
        "total_deployments": 1,
        "healthy": 1,
        "degraded": 0,
        "deployments": [
            {
                "name": "kubeops-backend",
                "namespace": "kubeops-lab",
                "desired_replicas": 1,
                "ready_replicas": 1,
                "available_replicas": 1,
                "status": "Healthy"
            }
        ]
    }


def mock_events():
    return {
        "total_events": 0,
        "warning_events": 0,
        "normal_events": 0,
        "events": []
    }


def mock_overview():
    return {
        "cluster": {
            "total_nodes": 3,
            "ready_nodes": 3,
            "not_ready_nodes": 0
        },
        "pods": {
            "total": 2,
            "running": 2,
            "pending": 0,
            "failed": 0,
            "with_restarts": 0
        },
        "namespaces": {
            "total": 2,
            "active": 2
        }
    }


def mock_diagnostics():
    return {
        "overall_status": "healthy",
        "nodes_checked": 3,
        "pods_checked": 2,
        "deployments_checked": 1,
        "events_checked": 0,
        "critical_findings": 0,
        "warning_findings": 0,
        "total_findings": 0,
        "findings": []
    }


def test_root():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["application"] == "KubeOps Lab"


def test_health():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


@patch("app.main.get_nodes", side_effect=mock_nodes)
def test_cluster_nodes(mock_function):
    response = client.get("/cluster/nodes")

    assert response.status_code == 200

    data = response.json()

    assert data["total_nodes"] == 3
    assert data["ready_nodes"] == 3
    assert len(data["nodes"]) == 3


@patch("app.main.get_pods", side_effect=mock_pods)
def test_cluster_pods(mock_function):
    response = client.get("/cluster/pods")

    assert response.status_code == 200

    data = response.json()

    assert data["total_pods"] == 2
    assert data["running"] == 2
    assert len(data["pods"]) == 2


@patch("app.main.get_namespaces", side_effect=mock_namespaces)
def test_cluster_namespaces(mock_function):
    response = client.get("/cluster/namespaces")

    assert response.status_code == 200

    data = response.json()

    assert data["total_namespaces"] == 2
    assert data["active_namespaces"] == 2


@patch("app.main.get_cluster_overview", side_effect=mock_overview)
def test_cluster_overview(mock_function):
    response = client.get("/cluster/overview")

    assert response.status_code == 200

    data = response.json()

    assert data["cluster"]["total_nodes"] == 3
    assert data["pods"]["running"] == 2
    assert data["namespaces"]["total"] == 2


@patch("app.analyzers.diagnostic_engine.get_events", side_effect=mock_events)
@patch("app.analyzers.diagnostic_engine.get_deployments", side_effect=mock_deployments)
@patch("app.analyzers.diagnostic_engine.get_pods", side_effect=mock_pods)
@patch("app.analyzers.diagnostic_engine.get_nodes", side_effect=mock_nodes)
def test_cluster_diagnostics(
    mock_nodes_function,
    mock_pods_function,
    mock_deployments_function,
    mock_events_function
):
    response = client.get("/cluster/diagnostics")

    assert response.status_code == 200

    data = response.json()

    assert data["overall_status"] == "healthy"
    assert data["critical_findings"] == 0
    assert data["warning_findings"] == 0
    assert data["findings"] == []
