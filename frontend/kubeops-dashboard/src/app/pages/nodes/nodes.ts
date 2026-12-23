import { Component, OnInit, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Cluster, NodesResponse } from '../../services/cluster';

@Component({
  selector: 'app-nodes',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './nodes.html',
  styleUrl: './nodes.css'
})
export class Nodes implements OnInit {
  data: NodesResponse | null = null;
  loading = true;
  error = '';

  constructor(
    private cluster: Cluster,
    private cdr: ChangeDetectorRef
  ) {}

  ngOnInit(): void {
    this.loadNodes();
  }

  loadNodes(): void {
    this.loading = true;
    this.error = '';
    this.cdr.markForCheck();

    this.cluster.getNodes().subscribe({
      next: (response) => {
        this.data = response;
        this.loading = false;
        this.cdr.markForCheck();
      },
      error: (err) => {
        console.error('Unable to load cluster nodes:', err);
        this.error = 'Unable to load cluster nodes. Please check the API connection.';
        this.loading = false;
        this.cdr.markForCheck();
      }
    });
  }
}
