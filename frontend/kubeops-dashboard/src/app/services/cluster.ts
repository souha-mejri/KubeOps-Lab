import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

const API_URL = 'http://192.168.158.10:30080';

export interface ClusterOverview {
  cluster: {
    total_nodes: number;
    ready_nodes: number;
    not_ready_nodes: number;
  };
  pods: {
    total: number;
    running: number;
    pending: number;
    failed: number;
    with_restarts: number;
  };
  namespaces: {
    total: number;
    active: number;
  };
}

export interface DiagnosticFinding {
  severity: string;
  resource: string;
  name: string;
  namespace: string;
  problem: string;
  recommendation: string;
}

export interface ClusterDiagnostics {
  overall_status: string;
  nodes_checked: number;
  pods_checked: number;
  deployments_checked: number;
  events_checked: number;
  critical_findings: number;
  warning_findings: number;
  total_findings: number;
  findings: DiagnosticFinding[];
}

export interface ClusterNode {
  name: string;
  status: string;
  ip: string | null;
  kubernetes_version: string;
  architecture: string;
}

export interface NodesResponse {
  total_nodes: number;
  ready_nodes: number;
  nodes: ClusterNode[];
}

export interface PodIssue {
  container: string;
  reason: string;
  message: string | null;
}

export interface ContainerTermination {
  reason: string | null;
  exit_code: number | null;
  started_at: string | null;
  finished_at: string | null;
}

export interface ContainerHistory {
  container: string;
  restart_count: number;
  ready: boolean;
  last_termination: ContainerTermination | null;
}

export interface ClusterPod {
  name: string;
  namespace: string;
  status: string;
  node: string | null;
  ready: boolean;
  ready_containers: number;
  total_containers: number;
  restart_count: number;
  container_history: ContainerHistory[];
  issues: PodIssue[];
}

export interface PodsResponse {
  total_pods: number;
  running: number;
  pending: number;
  failed: number;
  pods_with_restarts: number;
  pods: ClusterPod[];
}

export interface ClusterDeployment {
  name: string;
  namespace: string;
  desired_replicas: number;
  ready_replicas: number;
  available_replicas: number;
  status: string;
}

export interface DeploymentsResponse {
  total_deployments: number;
  healthy: number;
  degraded: number;
  deployments: ClusterDeployment[];
}

export interface ClusterEvent {
  name: string;
  namespace: string;
  type: string;
  reason: string | null;
  message: string | null;
  object_kind: string | null;
  object_name: string | null;
  count: number;
  first_timestamp: string | null;
  last_timestamp: string | null;
}

export interface EventsResponse {
  total_events: number;
  warning_events: number;
  normal_events: number;
  events: ClusterEvent[];
}

export interface CpuNodeMetric {
  node: string;
  cpu_cores: number;
  cpu_millicores: number;
}

export interface CpuContainerMetric {
  node: string;
  namespace: string;
  pod: string;
  container: string;
  cpu_cores: number;
  cpu_millicores: number;
}

export interface CpuMetrics {
  metric: string;
  unit: string;
  period: string;
  nodes: CpuNodeMetric[];
  containers: CpuContainerMetric[];
}

export interface MemoryNodeMetric {
  node: string;
  memory_bytes: number;
  memory_mib: number;
}

export interface MemoryContainerMetric {
  node: string;
  namespace: string;
  pod: string;
  container: string;
  memory_bytes: number;
  memory_mib: number;
}

export interface MemoryMetrics {
  metric: string;
  unit: string;
  nodes: MemoryNodeMetric[];
  containers: MemoryContainerMetric[];
}

export interface PrometheusNode {
  name: string;
  internal_ip: string;
  kubernetes_version: string;
  node_exporter_up: boolean;
}

export interface PrometheusNodeMetrics {
  total_nodes: number;
  node_exporter_up: number;
  nodes: PrometheusNode[];
}

@Injectable({
  providedIn: 'root',
})
export class Cluster {
  constructor(private http: HttpClient) {}

  getOverview(): Observable<ClusterOverview> {
    return this.http.get<ClusterOverview>(
      `${API_URL}/cluster/overview`
    );
  }

  getNodes(): Observable<NodesResponse> {
    return this.http.get<NodesResponse>(
      `${API_URL}/cluster/nodes`
    );
  }

  getPods(): Observable<PodsResponse> {
    return this.http.get<PodsResponse>(
      `${API_URL}/cluster/pods`
    );
  }

  getDeployments(): Observable<DeploymentsResponse> {
    return this.http.get<DeploymentsResponse>(
      `${API_URL}/cluster/deployments`
    );
  }

  getEvents(): Observable<EventsResponse> {
    return this.http.get<EventsResponse>(
      `${API_URL}/cluster/events`
    );
  }

  getDiagnostics(): Observable<ClusterDiagnostics> {
    return this.http.get<ClusterDiagnostics>(
      `${API_URL}/cluster/diagnostics`
    );
  }

  getCpuMetrics(): Observable<CpuMetrics> {
    return this.http.get<CpuMetrics>(
      `${API_URL}/metrics/cpu`
    );
  }

  getMemoryMetrics(): Observable<MemoryMetrics> {
    return this.http.get<MemoryMetrics>(
      `${API_URL}/metrics/memory`
    );
  }

  getPrometheusNodes(): Observable<PrometheusNodeMetrics> {
    return this.http.get<PrometheusNodeMetrics>(
      `${API_URL}/metrics/nodes`
    );
  }
}
