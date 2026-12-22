import json
import os
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import urlopen


PROMETHEUS_URL = os.getenv(
    "PROMETHEUS_URL",
    "http://kube-prometheus-stack-prometheus.monitoring.svc:9090"
)


def query_prometheus(promql):
    """
    Execute an instant PromQL query against Prometheus.
    """
    url = f"{PROMETHEUS_URL}/api/v1/query?{urlencode({'query': promql})}"

    try:
        with urlopen(url, timeout=10) as response:
            data = json.loads(response.read().decode("utf-8"))

    except (HTTPError, URLError, TimeoutError, OSError) as error:
        raise RuntimeError(
            f"Unable to connect to Prometheus: {error}"
        ) from error

    if data.get("status") != "success":
        raise RuntimeError(
            data.get("error", "Prometheus query failed")
        )

    return data.get("data", {}).get("result", [])


def parse_metric_value(result):
    """
    Convert a Prometheus sample into a numeric value.
    """
    try:
        return float(result["value"][1])
    except (KeyError, IndexError, TypeError, ValueError):
        return None


def get_cpu_metrics():
    """
    Retrieve CPU consumption by Kubernetes node and container.
    CPU values are expressed in millicores.
    """
    nodes_result = query_prometheus(
        'sum by (node) '
        '(rate(container_cpu_usage_seconds_total'
        '{container!="", image!=""}[5m]))'
    )

    containers_result = query_prometheus(
        'sum by (node, namespace, pod, container) '
        '(rate(container_cpu_usage_seconds_total'
        '{container!="", image!=""}[5m]))'
    )

    nodes = []

    for item in nodes_result:
        value = parse_metric_value(item)
        if value is None:
            continue

        nodes.append({
            "node": item["metric"].get("node", "unknown"),
            "cpu_cores": round(value, 6),
            "cpu_millicores": round(value * 1000, 2)
        })

    containers = []

    for item in containers_result:
        value = parse_metric_value(item)
        if value is None:
            continue

        labels = item["metric"]

        containers.append({
            "node": labels.get("node"),
            "namespace": labels.get("namespace"),
            "pod": labels.get("pod"),
            "container": labels.get("container"),
            "cpu_cores": round(value, 6),
            "cpu_millicores": round(value * 1000, 2)
        })

    return {
        "metric": "CPU",
        "unit": "millicores",
        "period": "5 minutes",
        "nodes": nodes,
        "containers": containers
    }


def get_memory_metrics():
    """
    Retrieve container memory working set by node and container.
    Memory values are expressed in MiB.
    """
    nodes_result = query_prometheus(
        'sum by (node) '
        '(container_memory_working_set_bytes'
        '{container!="", image!=""})'
    )

    containers_result = query_prometheus(
        'container_memory_working_set_bytes'
        '{container!="", image!=""}'
    )

    nodes = []

    for item in nodes_result:
        value = parse_metric_value(item)
        if value is None:
            continue

        nodes.append({
            "node": item["metric"].get("node", "unknown"),
            "memory_bytes": round(value, 2),
            "memory_mib": round(value / (1024 * 1024), 2)
        })

    containers = []

    for item in containers_result:
        value = parse_metric_value(item)
        if value is None:
            continue

        labels = item["metric"]

        containers.append({
            "node": labels.get("node"),
            "namespace": labels.get("namespace"),
            "pod": labels.get("pod"),
            "container": labels.get("container"),
            "memory_bytes": round(value, 2),
            "memory_mib": round(value / (1024 * 1024), 2)
        })

    return {
        "metric": "Memory working set",
        "unit": "MiB",
        "nodes": nodes,
        "containers": containers
    }


def get_node_metrics():
    """
    Retrieve Kubernetes node information and Node Exporter availability.
    """
    nodes_result = query_prometheus("kube_node_info")
    exporter_result = query_prometheus('up{job="node-exporter"}')

    exporters = {}

    for item in exporter_result:
        instance = item["metric"].get("instance", "")
        ip = instance.split(":")[0]
        value = parse_metric_value(item)

        exporters[ip] = value == 1 if value is not None else False

    nodes = []

    for item in nodes_result:
        labels = item["metric"]
        internal_ip = labels.get("internal_ip")

        nodes.append({
            "name": labels.get("node"),
            "internal_ip": internal_ip,
            "kubernetes_version": labels.get("kubelet_version"),
            "node_exporter_up": exporters.get(internal_ip, False)
        })

    return {
        "total_nodes": len(nodes),
        "node_exporter_up": sum(
            1 for node in nodes if node["node_exporter_up"]
        ),
        "nodes": nodes
    }
