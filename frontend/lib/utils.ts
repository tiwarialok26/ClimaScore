// ClimaScore — Utility Functions
import { type ClassValue, clsx } from 'clsx';
import { twMerge } from 'tailwind-merge';
import type { RiskLevel } from './types';

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function getRiskColor(score: number): string {
  if (score <= 25) return '#22c55e'; // green
  if (score <= 50) return '#f59e0b'; // amber
  if (score <= 75) return '#f97316'; // orange
  return '#ef4444'; // red
}

export function getRiskBgColor(score: number): string {
  if (score <= 25) return 'bg-emerald-50';
  if (score <= 50) return 'bg-amber-50';
  if (score <= 75) return 'bg-orange-50';
  return 'bg-red-50';
}

export function getRiskBorderColor(score: number): string {
  if (score <= 25) return 'border-emerald-200';
  if (score <= 50) return 'border-amber-200';
  if (score <= 75) return 'border-orange-200';
  return 'border-red-200';
}

export function getRiskTextColor(score: number): string {
  if (score <= 25) return 'text-emerald-700';
  if (score <= 50) return 'text-amber-700';
  if (score <= 75) return 'text-orange-700';
  return 'text-red-700';
}

export function getRiskLabel(score: number): RiskLevel {
  if (score <= 25) return 'Low';
  if (score <= 50) return 'Moderate';
  if (score <= 75) return 'High';
  return 'Very High';
}

export function getRiskIcon(riskType: string): string {
  const icons: Record<string, string> = {
    'Flood Risk': '🌊',
    'Water Stress': '💧',
    'Heat Risk': '🌡️',
    'Terrain Risk': '⛰️',
  };
  return icons[riskType] || '📊';
}

export function formatDate(dateString: string): string {
  return new Date(dateString).toLocaleDateString('en-IN', {
    year: 'numeric',
    month: 'long',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  });
}

export function getDataStatusBadge(status: string): { label: string; className: string } {
  switch (status) {
    case 'live':
      return { label: 'Live', className: 'bg-emerald-100 text-emerald-800' };
    case 'cached':
      return { label: 'Cached', className: 'bg-blue-100 text-blue-800' };
    case 'demo':
      return { label: 'Demo', className: 'bg-amber-100 text-amber-800' };
    default:
      return { label: 'Unavailable', className: 'bg-gray-100 text-gray-600' };
  }
}
