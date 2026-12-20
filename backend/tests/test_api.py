from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_root():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["application"] == "KubeOps Lab"


def test_health():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_cluster_nodes():
    response = client.get("/cluster/nodes")

    assert response.status_code == 200

    data = response.json()

    assert "total_nodes" in data
    assert "ready_nodes" in data
    assert "nodes" in data


def test_cluster_pods():
    response = client.get("/cluster/pods")

    assert response.status_code == 200

    data = response.json()

    assert "total_pods" in data
    assert "running" in data
    assert "pods" in data


def test_cluster_namespaces():
    response = client.get("/cluster/namespaces")

    assert response.status_code == 200

    data = response.json()

    assert "total_namespaces" in data
    assert "active_namespaces" in data


def test_cluster_overview():
    response = client.get("/cluster/overview")

    assert response.status_code == 200

    data = response.json()

    assert "cluster" in data
    assert "pods" in data
    assert "namespaces" in data


def test_cluster_diagnostics():
    response = client.get("/cluster/diagnostics")

    assert response.status_code == 200

    data = response.json()

    assert "overall_status" in data
    assert "critical_findings" in data
    assert "warning_findings" in data
    assert "findings" in data
