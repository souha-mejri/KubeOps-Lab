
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
}
