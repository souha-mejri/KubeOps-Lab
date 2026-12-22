from kubernetes import client, config
from kubernetes.config.config_exception import ConfigException


def get_kubernetes_client():
    """
    Connect to Kubernetes.
    Use in-cluster configuration when deployed inside Kubernetes,
    otherwise use the local kubeconfig file.
    """
    try:
        config.load_incluster_config()
        print("Connected using in-cluster configuration")

    except ConfigException:
        config.load_kube_config()
        print("Connected using local kubeconfig")

    return client.CoreV1Api()
def get_apps_client():
    """
    Return the Kubernetes Apps API client.
    Used to monitor Deployments.
    """
    try:
        config.load_incluster_config()
        print("Connected using in-cluster configuration")

    except ConfigException:
        config.load_kube_config()
        print("Connected using local kubeconfig")

    return client.AppsV1Api()
def get_deployments():
    """
    Retrieve deployments from all namespaces.
    Monitor desired, ready and available replicas.
    """
    apps_v1 = get_apps_client()
    response = apps_v1.list_deployment_for_all_namespaces()

    deployments = []

    for deployment in response.items:
        desired = deployment.spec.replicas or 0
        ready = deployment.status.ready_replicas or 0
        available = deployment.status.available_replicas or 0

        deployments.append({
            "name": deployment.metadata.name,
            "namespace": deployment.metadata.namespace,
            "desired_replicas": desired,
            "ready_replicas": ready,
            "available_replicas": available,
            "status": "Healthy" if available >= desired else "Degraded"
        })

    return {
        "total_deployments": len(deployments),
        "healthy": sum(
            1 for deployment in deployments
            if deployment["status"] == "Healthy"
        ),
        "degraded": sum(
            1 for deployment in deployments
            if deployment["status"] == "Degraded"
        ),
        "deployments": deployments
    }
def get_events():
    """
    Retrieve Kubernetes events from all namespaces.
    Focus on Warning and Normal events.
    """
    v1 = get_kubernetes_client()
    response = v1.list_event_for_all_namespaces()

    events = []

    for event in response.items:
        events.append({
            "name": event.metadata.name,
            "namespace": event.metadata.namespace,
            "type": event.type or "Unknown",
            "reason": event.reason,
            "message": event.message,
            "object_kind": event.involved_object.kind,
            "object_name": event.involved_object.name,
            "count": event.count or 1,
            "first_timestamp": (
                event.first_timestamp.isoformat()
                if event.first_timestamp else None
            ),
            "last_timestamp": (
                event.last_timestamp.isoformat()
                if event.last_timestamp else None
            )
        })

    events.sort(
        key=lambda event: event["last_timestamp"] or "",
        reverse=True
    )

    return {
        "total_events": len(events),
        "warning_events": sum(
            1 for event in events if event["type"] == "Warning"
        ),
        "normal_events": sum(
            1 for event in events if event["type"] == "Normal"
        ),
        "events": events
    }
def get_nodes():
    """
    Retrieve nodes information from the Kubernetes cluster.
    """
    v1 = get_kubernetes_client()
    nodes_response = v1.list_node()

    nodes = []

    for node in nodes_response.items:

        # Detect node readiness
        ready_status = "Unknown"

        for condition in node.status.conditions or []:
            if condition.type == "Ready":
                ready_status = "Ready" if condition.status == "True" else "NotReady"
                break

        # Retrieve internal IP
        internal_ip = None

        for address in node.status.addresses or []:
            if address.type == "InternalIP":
                internal_ip = address.address
                break

        nodes.append({
            "name": node.metadata.name,
            "status": ready_status,
            "ip": internal_ip,
            "kubernetes_version": node.status.node_info.kubelet_version,
            "architecture": node.status.node_info.architecture
        })

    return {
        "total_nodes": len(nodes),
        "ready_nodes": sum(1 for node in nodes if node["status"] == "Ready"),
        "nodes": nodes
    }

def get_pods():
    """
    Retrieve pods from all namespaces.
    Detect current container issues and preserve restart history.
    """
    v1 = get_kubernetes_client()
    response = v1.list_pod_for_all_namespaces()

    pods = []

    for pod in response.items:
        phase = pod.status.phase or "Unknown"
        container_statuses = pod.status.container_statuses or []

        restart_count = sum(
            container.restart_count or 0
            for container in container_statuses
        )

        ready_containers = sum(
            1 for container in container_statuses
            if container.ready
        )

        total_containers = len(container_statuses)

        # A pod is healthy only when all its containers are running and ready.
        is_ready = (
            total_containers > 0
            and ready_containers == total_containers
            and all(
                container.state
                and container.state.running
                for container in container_statuses
            )
        )

        issues = []
        container_history = []

        for container in container_statuses:
            state = container.state
            last_state = container.last_state

            # Detect CURRENT container problems.
            if state and state.waiting and state.waiting.reason:
                issues.append({
                    "container": container.name,
                    "reason": state.waiting.reason,
                    "message": state.waiting.message
                })

            if (
                state
                and state.terminated
                and state.terminated.exit_code != 0
            ):
                issues.append({
                    "container": container.name,
                    "reason": (
                        state.terminated.reason or "Terminated"
                    ),
                    "message": state.terminated.message
                })

            # Preserve previous termination as historical information.
            last_termination = None

            if last_state and last_state.terminated:
                termination = last_state.terminated

                last_termination = {
                    "reason": termination.reason,
                    "exit_code": termination.exit_code,
                    "started_at": (
                        termination.started_at.isoformat()
                        if termination.started_at else None
                    ),
                    "finished_at": (
                        termination.finished_at.isoformat()
                        if termination.finished_at else None
                    )
                }

            container_history.append({
                "container": container.name,
                "restart_count": container.restart_count or 0,
                "ready": container.ready,
                "last_termination": last_termination
            })

        pods.append({
            "name": pod.metadata.name,
            "namespace": pod.metadata.namespace,
            "status": phase,
            "node": pod.spec.node_name,
            "ready": is_ready,
            "ready_containers": ready_containers,
            "total_containers": total_containers,
            "restart_count": restart_count,
            "container_history": container_history,
            "issues": issues
        })

    return {
        "total_pods": len(pods),
        "running": sum(
            1 for pod in pods if pod["status"] == "Running"
        ),
        "pending": sum(
            1 for pod in pods if pod["status"] == "Pending"
        ),
        "failed": sum(
            1 for pod in pods if pod["status"] == "Failed"
        ),
        "pods_with_restarts": sum(
            1 for pod in pods if pod["restart_count"] > 0
        ),
        "pods": pods
    }

def get_namespaces():
    """
    Retrieve all namespaces from the Kubernetes cluster.
    """
    v1 = get_kubernetes_client()
    response = v1.list_namespace()

    namespaces = []

    for namespace in response.items:
        namespaces.append({
            "name": namespace.metadata.name,
            "status": namespace.status.phase,
            "created_at": namespace.metadata.creation_timestamp.isoformat()
        })

    return {
        "total_namespaces": len(namespaces),
        "active_namespaces": sum(
            1 for namespace in namespaces
            if namespace["status"] == "Active"
        ),
        "namespaces": namespaces
    }
def get_cluster_overview():
    """
    Build a global overview of the Kubernetes cluster.
    """

    nodes = get_nodes()
    pods = get_pods()
    namespaces = get_namespaces()

    return {
        "cluster": {
            "total_nodes": nodes["total_nodes"],
            "ready_nodes": nodes["ready_nodes"],
            "not_ready_nodes": (
                nodes["total_nodes"] - nodes["ready_nodes"]
            )
        },
        "pods": {
            "total": pods["total_pods"],
            "running": pods["running"],
            "pending": pods["pending"],
            "failed": pods["failed"],
            "with_restarts": pods["pods_with_restarts"]
        },
        "namespaces": {
            "total": namespaces["total_namespaces"],
            "active": namespaces["active_namespaces"]
        }
    }
