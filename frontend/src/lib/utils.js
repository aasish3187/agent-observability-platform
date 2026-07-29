import { clsx } from "clsx";
import { twMerge } from "tailwind-merge";

/**
 * Merges tailwind classes safely
 */
export function cn(...inputs) {
  return twMerge(clsx(inputs));
}

/**
 * Formats a number as USD currency
 */
export function formatCurrency(value) {
  if (value === undefined || value === null) return "$0.00";
  return new Intl.NumberFormat("en-US", {
    style: "currency",
    currency: "USD",
  }).format(value);
}

/**
 * Formats a number with thousands separators
 */
export function formatNumber(value) {
  if (value === undefined || value === null) return "0";
  return new Intl.NumberFormat("en-US").format(value);
}

/**
 * Returns a relative time string (e.g. "2 mins ago")
 */
export function timeAgo(dateString) {
  if (!dateString) return "";
  
  const date = new Date(dateString);
  if (isNaN(date.getTime())) return "Unknown time";
  
  const seconds = Math.floor((new Date() - date) / 1000);
  
  let interval = seconds / 31536000;
  if (interval > 1) return Math.floor(interval) + " years ago";
  
  interval = seconds / 2592000;
  if (interval > 1) return Math.floor(interval) + " months ago";
  
  interval = seconds / 86400;
  if (interval > 1) {
    const days = Math.floor(interval);
    return days === 1 ? "yesterday" : days + " days ago";
  }
  
  interval = seconds / 3600;
  if (interval > 1) {
    const hours = Math.floor(interval);
    return hours === 1 ? "1 hr ago" : hours + " hrs ago";
  }
  
  interval = seconds / 60;
  if (interval > 1) {
    const mins = Math.floor(interval);
    return mins === 1 ? "1 min ago" : mins + " mins ago";
  }
  
  return "just now";
}

/**
 * Helper to get status color badge class
 */
export function getStatusColorClass(status) {
  switch (status?.toLowerCase()) {
    case "active":
    case "healthy":
    case "success":
      return "bg-success/20 text-emerald-300 border border-success/30 shadow-[0_0_10px_rgba(16,185,129,0.2)]";
    case "degraded":
    case "warning":
      return "bg-warning/20 text-amber-300 border border-warning/30 shadow-[0_0_10px_rgba(245,158,11,0.2)]";
    case "failed":
    case "error":
    case "blocked":
      return "bg-error/20 text-red-300 border border-error/30 shadow-[0_0_10px_rgba(244,63,94,0.2)]";
    default:
      return "bg-slate-500/20 text-slate-300 border border-slate-500/30";
  }
}

/**
 * Helper to get status dot class
 */
export function getStatusDotClass(status) {
  switch (status?.toLowerCase()) {
    case "active":
    case "healthy":
    case "success":
      return "bg-success shadow-[0_0_5px_rgba(16,185,129,0.8)]";
    case "degraded":
    case "warning":
      return "bg-warning shadow-[0_0_5px_rgba(245,158,11,0.8)]";
    case "failed":
    case "error":
    case "blocked":
      return "bg-error shadow-[0_0_5px_rgba(244,63,94,0.8)]";
    default:
      return "bg-slate-400";
  }
}
