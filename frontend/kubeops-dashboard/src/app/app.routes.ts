import { Routes } from '@angular/router';
import { Overview } from './pages/overview/overview';
import { Nodes } from './pages/nodes/nodes';
import { Pods } from './pages/pods/pods';
import { Deployments } from './pages/deployments/deployments';
import { Diagnostics } from './pages/diagnostics/diagnostics';
import { Events } from './pages/events/events';

export const routes: Routes = [
  { path: '', redirectTo: 'overview', pathMatch: 'full' },
  { path: 'overview', component: Overview },
  { path: 'nodes', component: Nodes },
  { path: 'pods', component: Pods },
  { path: 'deployments', component: Deployments },
  { path: 'diagnostics', component: Diagnostics },
  { path: 'events', component: Events },
  { path: '**', redirectTo: 'overview' }
];
