import {
  Component,
  OnInit,
  inject,
  ChangeDetectorRef,
  DestroyRef
} from '@angular/core';

import { CommonModule } from '@angular/common';

import { takeUntilDestroyed } from '@angular/core/rxjs-interop';

import {
  Cluster,
  ClusterOverview,
  ClusterDiagnostics,
  CpuMetrics,
  MemoryMetrics,
  PrometheusNodeMetrics,
  CpuContainerMetric,
  MemoryContainerMetric
} from '../../services/cluster';

import {
  EMPTY,
  forkJoin,
  interval
} from 'rxjs';

import {
  catchError,
  startWith,
  switchMap
} from 'rxjs/operators';

@Component({
  selector: 'app-overview',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './overview.html'
})
export class Overview implements OnInit {

  private clusterService = inject(Cluster);
  private cdr = inject(ChangeDetectorRef);
  private destroyRef = inject(DestroyRef);

  overview: ClusterOverview | null = null;
  diagnostics: ClusterDiagnostics | null = null;

  cpuMetrics: CpuMetrics | null = null;
  memoryMetrics: MemoryMetrics | null = null;
  prometheusNodes: PrometheusNodeMetrics | null = null;

  loading = true;
  error: string | null = null;

  metricsLoading = true;
  metricsError: string | null = null;

  lastMetricsUpdate: Date | null = null;

  ngOnInit(): void {
    this.loadOverview();
    this.loadDiagnostics();
    this.startMetricsMonitoring();
  }

  loadOverview(): void {
    this.loading = true;
    this.error = null;

    this.clusterService.getOverview().subscribe({
      next: (data) => {
        this.overview = data;
        this.loading = false;
        this.cdr.markForCheck();

        console.log('Cluster overview:', data);
      },
      error: (err) => {
        console.error('API error:', err);
        this.error = 'Unable to connect to Kubernetes API';
        this.loading = false;
        this.cdr.markForCheck();
      }
    });
  }

  loadDiagnostics(): void {
    this.clusterService.getDiagnostics().subscribe({
      next: (data) => {
        this.diagnostics = data;
        this.cdr.markForCheck();

        console.log('Cluster diagnostics updated:', {
          status: data.overall_status,
          warnings: data.warning_findings,
          critical: data.critical_findings,
          total: data.total_findings
        });
      },
      error: (err) => {
        console.error('Diagnostics API error:', err);
      }
    });
  }

  startMetricsMonitoring(): void {
    interval(30000)
      .pipe(
        startWith(0),

        switchMap(() =>
          forkJoin({
            cpu: this.clusterService.getCpuMetrics(),
            memory: this.clusterService.getMemoryMetrics(),
            nodes: this.clusterService.getPrometheusNodes()
          }).pipe(
            catchError((err) => {
              console.error('Prometheus metrics error:', err);
              this.metricsError = 'Unable to retrieve Prometheus metrics.';
              this.metricsLoading = false;
              this.cdr.markForCheck();

              return EMPTY;
            })
          )
        ),

        takeUntilDestroyed(this.destroyRef)
      )
      .subscribe((data) => {
        this.cpuMetrics = data.cpu;
        this.memoryMetrics = data.memory;
        this.prometheusNodes = data.nodes;

        this.metricsLoading = false;
        this.metricsError = null;
        this.lastMetricsUpdate = new Date();

        this.cdr.markForCheck();

        console.log('Prometheus metrics:', data);
      });
  }

  get topCpuContainers(): CpuContainerMetric[] {
    return [...(this.cpuMetrics?.containers ?? [])]
      .sort((a, b) => b.cpu_millicores - a.cpu_millicores)
      .slice(0, 5);
  }

  get topMemoryContainers(): MemoryContainerMetric[] {
    return [...(this.memoryMetrics?.containers ?? [])]
      .sort((a, b) => b.memory_mib - a.memory_mib)
      .slice(0, 5);
  }

  get maxNodeCpu(): number {
    return Math.max(
      ...(this.cpuMetrics?.nodes.map(node => node.cpu_millicores) ?? [0]),
      1
    );
  }

  get maxNodeMemory(): number {
    return Math.max(
      ...(this.memoryMetrics?.nodes.map(node => node.memory_mib) ?? [0]),
      1
    );
  }
}
