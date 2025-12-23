import { ReactNode } from 'react';

interface StatusBadgeProps {
  status: 'success' | 'failed' | 'running' | 'pending';
  className?: string;
}

type BadgeStatus = StatusBadgeProps['status'];

export const StatusBadge = ({ status, className = '' }: StatusBadgeProps) => {
  const getStatusStyles = (status: BadgeStatus) => {
    switch (status) {
      case 'success':
        return 'text-emerald-700 dark:text-emerald-300 bg-emerald-100 dark:bg-emerald-900/30 border-emerald-200 dark:border-emerald-700';
      case 'failed':
        return 'text-red-700 dark:text-red-300 bg-red-100 dark:bg-red-900/30 border-red-200 dark:border-red-700';
      case 'running':
        return 'text-blue-700 dark:text-blue-300 bg-blue-100 dark:bg-blue-900/30 border-blue-200 dark:border-blue-700';
      case 'pending':
        return 'text-slate-700 dark:text-slate-300 bg-slate-100 dark:bg-slate-800 border-slate-200 dark:border-slate-600';
      default:
        return 'text-slate-700 dark:text-slate-300 bg-slate-100 dark:bg-slate-800 border-slate-200 dark:border-slate-600';
    }
  };

  return (
    <span className={`px-3 py-1 rounded-full text-xs font-semibold border ${getStatusStyles(status)} ${className}`}>
      {status.toUpperCase()}
    </span>
  );
};

interface SeverityBadgeProps {
  severity: 'low' | 'medium' | 'high' | 'critical';
  className?: string;
}

type BadgeSeverity = SeverityBadgeProps['severity'];

export const SeverityBadge = ({ severity, className = '' }: SeverityBadgeProps) => {
  const getSeverityStyles = (severity: BadgeSeverity) => {
    switch (severity) {
      case 'low':
        return 'text-green-700 dark:text-green-300 bg-green-100 dark:bg-green-900/30 border-green-200 dark:border-green-700';
      case 'medium':
        return 'text-yellow-700 dark:text-yellow-300 bg-yellow-100 dark:bg-yellow-900/30 border-yellow-200 dark:border-yellow-700';
      case 'high':
        return 'text-orange-700 dark:text-orange-300 bg-orange-100 dark:bg-orange-900/30 border-orange-200 dark:border-orange-700';
      case 'critical':
        return 'text-red-700 dark:text-red-300 bg-red-100 dark:bg-red-900/30 border-red-200 dark:border-red-700';
      default:
        return 'text-slate-700 dark:text-slate-300 bg-slate-100 dark:bg-slate-800 border-slate-200 dark:border-slate-600';
    }
  };

  return (
    <span className={`px-3 py-1 rounded-full text-xs font-semibold border ${getSeverityStyles(severity)} ${className}`}>
      {severity.toUpperCase()}
    </span>
  );
};

interface IconBadgeProps {
  variant: 'primary' | 'secondary' | 'success' | 'warning' | 'danger';
  icon: ReactNode;
  className?: string;
}

export const IconBadge = ({ variant, icon, className = '' }: IconBadgeProps) => {
  const getVariantStyles = (variant: IconBadgeProps['variant']) => {
    switch (variant) {
      case 'primary':
        return 'bg-blue-500 dark:bg-blue-600';
      case 'secondary':
        return 'bg-slate-500 dark:bg-slate-600';
      case 'success':
        return 'bg-emerald-500 dark:bg-emerald-600';
      case 'warning':
        return 'bg-amber-500 dark:bg-amber-600';
      case 'danger':
        return 'bg-red-500 dark:bg-red-600';
      default:
        return 'bg-slate-500 dark:bg-slate-600';
    }
  };

  return (
    <div className={`inline-flex items-center justify-center w-8 h-8 rounded-full text-white ${getVariantStyles(variant)} ${className}`}>
      {icon}
    </div>
  );
};