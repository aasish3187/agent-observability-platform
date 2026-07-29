import { cn, getStatusColorClass, getStatusDotClass } from "../lib/utils";

export default function StatusBadge({ status, text, showDot = true, className }) {
  const normalizedStatus = status?.toLowerCase() || "unknown";
  const displayText = text || status || "Unknown";

  return (
    <span className={cn(
      "px-2 py-0.5 rounded-full text-[10px] font-bold tracking-wider uppercase flex items-center gap-1.5 backdrop-blur-md",
      getStatusColorClass(normalizedStatus),
      className
    )}>
      {showDot && (
        <span className={cn(
          "w-1.5 h-1.5 rounded-full animate-pulse",
          getStatusDotClass(normalizedStatus)
        )}></span>
      )}
      {displayText}
    </span>
  );
}
