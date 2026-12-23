import { Component, OnInit, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Cluster, DeploymentsResponse } from '../../services/cluster';

@Component({
  selector: 'app-deployments',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './deployments.html',
  styleUrl: './deployments.css'
})
export class Deployments implements OnInit {
  data: DeploymentsResponse | null = null;
  loading = true;
  error = '';

  constructor(private cluster: Cluster, private cdr: ChangeDetectorRef) {}

  ngOnInit(): void {
    this.loadDeployments();
  }

  loadDeployments(): void {
    this.loading = true;
    this.error = '';
    this.cdr.markForCheck();

    this.cluster.getDeployments().subscribe({
      next: response => {
        this.data = response;
        this.loading = false;
        this.cdr.markForCheck();
      },
      error: err => {
        console.error('Unable to load deployments:', err);
        this.error = 'Unable to load Kubernetes deployments.';
        this.loading = false;
        this.cdr.markForCheck();
      }
    });
  }
}
