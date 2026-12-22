from datetime import datetime, timedelta, timezone

from app.services.kubernetes_service import (
    get_nodes,
    get_pods,
    get_deployments,
    get_events,
)

EVENT_RECENCY_MINUTES = 10


def is_recent_event(event):
    """Return True if the Kubernetes event is recent."""
    timestamp = event.get("last_timestamp")

    # Keep compatibility with events without timestamps.
    if not timestamp:
        return True

    try:
        event_time = datetime.fromisoformat(
            timestamp.replace("Z", "+00:00")
        )

        if event_time.tzinfo is None:
            event_time = event_time.replace(tzinfo=timezone.utc)

        threshold = datetime.now(timezone.utc) - timedelta(
            minutes=EVENT_RECENCY_MINUTES
        )

        return event_time >= threshold

    except (ValueError, TypeError):
        return True


def run_diagnostics():
    nodes_data = get_nodes()
    pods_data = get_pods()
    deployments_data = get_deployments()
    events_data = get_events()

    findings = []

    # 1. Check Kubernetes nodes
    for node in nodes_data["nodes"]:
        if node["status"] != "Ready":
            findings.append({
                "severity": "critical",
                "resource": "node",
                "name": node["name"],
                "problem": "Node is not Ready",
                "recommendation": (
                    "Check kubelet, container runtime "
                    "and node connectivity."
                ),
            })

    # 2. Check Kubernetes deployments
    for deployment in deployments_data["deployments"]:
        if deployment["status"] == "Degraded":
            missing_replicas = (
                deployment["desired_replicas"]
                - deployment["available_replicas"]
            )

            findings.append({
                "severity": "critical",
                "resource": "deployment",
                "name": deployment["name"],
                "namespace": deployment["namespace"],
                "problem": (
                    f"{missing_replicas} replica(s) unavailable "
                    f"({deployment['available_replicas']}/"
                    f"{deployment['desired_replicas']} available)"
                ),
                "recommendation": (
                    "Inspect the Deployment pods, events, resource limits "
                    "and container logs."
                ),
            })

    # 3. Check Kubernetes pods
    for pod in pods_data["pods"]:

        if pod["status"] == "Failed":
            findings.append({
                "severity": "critical",
                "resource": "pod",
                "name": pod["name"],
                "namespace": pod["namespace"],
                "problem": "Pod has Failed status",
                "recommendation": (
                    "Inspect pod events and container logs."
                ),
            })

        elif pod["status"] == "Pending":
            findings.append({
                "severity": "warning",
                "resource": "pod",
                "name": pod["name"],
                "namespace": pod["namespace"],
                "problem": "Pod is Pending",
                "recommendation": (
                    "Check scheduling events, available resources "
                    "and node selectors."
                ),
            })

        # Detect current container issues
        for issue in pod["issues"]:
            reason = issue["reason"]

            severity = (
                "critical"
                if reason in (
                    "CrashLoopBackOff",
                    "ImagePullBackOff",
                    "ErrImagePull",
                )
                else "warning"
            )

            findings.append({
                "severity": severity,
                "resource": "container",
                "name": pod["name"],
                "namespace": pod["namespace"],
                "problem": reason,
                "recommendation": (
                    "Inspect container logs, configuration "
                    "and image availability."
                ),
            })

        # A previous restart is not necessarily a current problem.
        # Report it only if the pod is currently not ready.
        if pod["restart_count"] > 0 and pod.get("ready") is False:
            findings.append({
                "severity": "warning",
                "resource": "pod",
                "name": pod["name"],
                "namespace": pod["namespace"],
                "problem": (
                    f"{pod['restart_count']} container restart(s), "
                    "pod is not ready"
                ),
                "recommendation": (
                    "Inspect container logs and previous termination reasons."
                ),
            })

        # Compatibility with older test fixtures without a ready field.
        elif pod["restart_count"] > 0 and "ready" not in pod:
            findings.append({
                "severity": "warning",
                "resource": "pod",
                "name": pod["name"],
                "namespace": pod["namespace"],
                "problem": (
                    f"{pod['restart_count']} container restart(s)"
                ),
                "recommendation": (
                    "Inspect container logs and previous termination reasons."
                ),
            })

    # 4. Check recent Kubernetes Warning Events
    for event in events_data["events"]:
        if (
            event["type"] == "Warning"
            and is_recent_event(event)
        ):
            findings.append({
                "severity": "warning",
                "resource": event["object_kind"],
                "name": event["object_name"],
                "namespace": event["namespace"],
                "problem": (
                    f"{event['reason']}: {event['message']}"
                ),
                "recommendation": (
                    "Inspect the affected resource, its configuration "
                    "and related Kubernetes events."
                ),
            })

    critical_count = sum(
        1 for finding in findings
        if finding["severity"] == "critical"
    )

    warning_count = sum(
        1 for finding in findings
        if finding["severity"] == "warning"
    )

    if critical_count:
        overall_status = "critical"
    elif warning_count:
        overall_status = "warning"
    else:
        overall_status = "healthy"

    return {
        "overall_status": overall_status,
        "nodes_checked": nodes_data["total_nodes"],
        "pods_checked": pods_data["total_pods"],
        "deployments_checked": deployments_data["total_deployments"],
        "events_checked": events_data["total_events"],
        "critical_findings": critical_count,
        "warning_findings": warning_count,
        "total_findings": len(findings),
        "findings": findings,
    }
