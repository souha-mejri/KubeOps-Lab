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
