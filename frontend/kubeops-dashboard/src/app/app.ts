
import { Component, OnInit, inject, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import {
  Cluster,
  ClusterOverview,
  ClusterDiagnostics
} from './services/cluster';

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './app.html',
  styleUrl: './app.css'
})
export class App implements OnInit {

  private clusterService = inject(Cluster);
  private cdr = inject(ChangeDetectorRef);

  overview: ClusterOverview | null = null;
  diagnostics: ClusterDiagnostics | null = null;

  loading = true;
  error: string | null = null;

  ngOnInit(): void {
    this.loadOverview();
    this.loadDiagnostics();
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

        console.log('Cluster diagnostics:', data);
      },
      error: (err) => {
        console.error('Diagnostics API error:', err);
      }
    });
  }
}
