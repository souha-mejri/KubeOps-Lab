import { Component, OnInit, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Cluster, PodsResponse } from '../../services/cluster';

@Component({
  selector: 'app-pods',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './pods.html',
  styleUrl: './pods.css'
})
export class Pods implements OnInit {
  data: PodsResponse | null = null;
  loading = true;
  error = '';

  constructor(private cluster: Cluster, private cdr: ChangeDetectorRef) {}

  ngOnInit(): void {
    this.loadPods();
  }

  loadPods(): void {
    this.loading = true;
    this.error = '';
    this.cdr.markForCheck();

    this.cluster.getPods().subscribe({
      next: response => {
        this.data = response;
        this.loading = false;
        this.cdr.markForCheck();
      },
      error: err => {
        console.error('Unable to load pods:', err);
        this.error = 'Unable to load Kubernetes pods.';
        this.loading = false;
        this.cdr.markForCheck();
      }
    });
  }
}
