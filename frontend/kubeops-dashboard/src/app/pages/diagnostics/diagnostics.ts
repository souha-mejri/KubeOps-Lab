import { Component, OnInit, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Cluster, ClusterDiagnostics } from '../../services/cluster';

@Component({
  selector: 'app-diagnostics',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './diagnostics.html',
  styleUrl: './diagnostics.css'
})
export class Diagnostics implements OnInit {
  data: ClusterDiagnostics | null = null;
  loading = true;
  error = '';

  constructor(private cluster: Cluster, private cdr: ChangeDetectorRef) {}

  ngOnInit(): void {
    this.loadDiagnostics();
  }

  loadDiagnostics(): void {
    this.loading = true;
    this.error = '';
    this.cdr.markForCheck();

    this.cluster.getDiagnostics().subscribe({
      next: response => {
        this.data = response;
        this.loading = false;
        this.cdr.markForCheck();
      },
      error: err => {
        console.error('Unable to load diagnostics:', err);
        this.error = 'Unable to load cluster diagnostics.';
        this.loading = false;
        this.cdr.markForCheck();
      }
    });
  }
}
