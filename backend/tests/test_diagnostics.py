from unittest.mock import patch

from app.analyzers.diagnostic_engine import run_diagnostics


@patch("app.analyzers.diagnostic_engine.get_pods")
@patch("app.analyzers.diagnostic_engine.get_nodes")
def test_healthy_cluster(mock_nodes, mock_pods):

    mock_nodes.return_value = {
        "total_nodes": 3,
        "ready_nodes": 3,
        "nodes": [
            {"name": "master", "status": "Ready"},
            {"name": "worker1", "status": "Ready"},
            {"name": "worker2", "status": "Ready"}
        ]
    }

    mock_pods.return_value = {
        "total_pods": 2,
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

    result = run_diagnostics()

    assert result["overall_status"] == "healthy"
    assert result["critical_findings"] == 0
    assert result["warning_findings"] == 0
    assert result["total_findings"] == 0

@patch("app.analyzers.diagnostic_engine.get_pods")
@patch("app.analyzers.diagnostic_engine.get_nodes")
def test_node_not_ready(mock_nodes, mock_pods):

    mock_nodes.return_value = {
        "total_nodes": 1,
        "ready_nodes": 0,
        "nodes": [
            {"name": "worker1", "status": "NotReady"}
        ]
    }

    mock_pods.return_value = {
        "total_pods": 0,
        "pods": []
    }

    result = run_diagnostics()

    assert result["overall_status"] == "critical"
    assert result["critical_findings"] == 1
    assert result["findings"][0]["problem"] == "Node is not Ready"


@patch("app.analyzers.diagnostic_engine.get_pods")
@patch("app.analyzers.diagnostic_engine.get_nodes")
def test_pod_failed(mock_nodes, mock_pods):

    mock_nodes.return_value = {
        "total_nodes": 1,
        "ready_nodes": 1,
        "nodes": [
            {"name": "master", "status": "Ready"}
        ]
    }

    mock_pods.return_value = {
        "total_pods": 1,
        "pods": [
            {
                "name": "database",
                "namespace": "default",
                "status": "Failed",
                "issues": [],
                "restart_count": 0
            }
        ]
    }

    result = run_diagnostics()

    assert result["overall_status"] == "critical"
    assert result["critical_findings"] == 1
    assert result["findings"][0]["problem"] == "Pod has Failed status"


@patch("app.analyzers.diagnostic_engine.get_pods")
@patch("app.analyzers.diagnostic_engine.get_nodes")
def test_crash_loop_back_off(mock_nodes, mock_pods):

    mock_nodes.return_value = {
        "total_nodes": 1,
        "ready_nodes": 1,
        "nodes": [
            {"name": "master", "status": "Ready"}
        ]
    }

    mock_pods.return_value = {
        "total_pods": 1,
        "pods": [
            {
                "name": "backend",
                "namespace": "default",
                "status": "Running",
                "issues": [
                    {
                        "container": "backend",
                        "reason": "CrashLoopBackOff",
                        "message": "Container repeatedly crashes"
                    }
                ],
                "restart_count": 3
            }
        ]
    }

    result = run_diagnostics()

    assert result["overall_status"] == "critical"
    assert result["critical_findings"] == 1
    assert result["warning_findings"] == 1

@patch("app.analyzers.diagnostic_engine.get_events")
@patch("app.analyzers.diagnostic_engine.get_deployments")
@patch("app.analyzers.diagnostic_engine.get_pods")
@patch("app.analyzers.diagnostic_engine.get_nodes")
def test_deployment_degraded(
    mock_nodes,
    mock_pods,
    mock_deployments,
    mock_events
):
    mock_nodes.return_value = {
        "total_nodes": 1,
        "ready_nodes": 1,
        "nodes": [{"name": "master", "status": "Ready"}]
    }

    mock_pods.return_value = {
        "total_pods": 0,
        "pods": []
    }

    mock_deployments.return_value = {
        "total_deployments": 1,
        "healthy": 0,
        "degraded": 1,
        "deployments": [{
            "name": "backend",
            "namespace": "default",
            "desired_replicas": 3,
            "ready_replicas": 1,
            "available_replicas": 1,
            "status": "Degraded"
        }]
    }

    mock_events.return_value = {
        "total_events": 0,
        "warning_events": 0,
        "normal_events": 0,
        "events": []
    }

    result = run_diagnostics()

    assert result["overall_status"] == "critical"
    assert result["critical_findings"] == 1
    assert result["findings"][0]["resource"] == "deployment"
    assert "2 replica(s) unavailable" in result["findings"][0]["problem"]
@patch("app.analyzers.diagnostic_engine.get_events")
@patch("app.analyzers.diagnostic_engine.get_deployments")
@patch("app.analyzers.diagnostic_engine.get_pods")
@patch("app.analyzers.diagnostic_engine.get_nodes")
def test_warning_event(
    mock_nodes,
    mock_pods,
    mock_deployments,
    mock_events
):
    mock_nodes.return_value = {
        "total_nodes": 1,
        "ready_nodes": 1,
        "nodes": [{"name": "master", "status": "Ready"}]
    }

    mock_pods.return_value = {
        "total_pods": 0,
        "pods": []
    }

    mock_deployments.return_value = {
        "total_deployments": 0,
        "healthy": 0,
        "degraded": 0,
        "deployments": []
    }

    mock_events.return_value = {
        "total_events": 1,
        "warning_events": 1,
        "normal_events": 0,
        "events": [{
            "type": "Warning",
            "reason": "FailedScheduling",
            "message": "Insufficient memory",
            "object_kind": "Pod",
            "object_name": "backend",
            "namespace": "default"
        }]
    }

    result = run_diagnostics()

    assert result["overall_status"] == "warning"
    assert result["warning_findings"] == 1
    assert result["findings"][0]["resource"] == "Pod"
    assert "FailedScheduling" in result["findings"][0]["problem"]
