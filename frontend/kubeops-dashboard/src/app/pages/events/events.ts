import { Component, OnInit, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Cluster, EventsResponse } from '../../services/cluster';

@Component({
  selector: 'app-events',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './events.html',
  styleUrl: './events.css'
})
export class Events implements OnInit {
  data: EventsResponse | null = null;
  loading = true;
  error = '';

  constructor(private cluster: Cluster, private cdr: ChangeDetectorRef) {}

  ngOnInit(): void {
    this.loadEvents();
  }

  loadEvents(): void {
    this.loading = true;
    this.error = '';
    this.cdr.markForCheck();

    this.cluster.getEvents().subscribe({
      next: response => {
        this.data = response;
        this.loading = false;
        this.cdr.markForCheck();
      },
      error: err => {
        console.error('Unable to load events:', err);
        this.error = 'Unable to load Kubernetes events.';
        this.loading = false;
        this.cdr.markForCheck();
      }
    });
  }
}
