import { cn } from "../lib/utils";

export default function KPICard({ 
  title, 
  value, 
  icon, 
  iconColorClass = "text-primary", 
  trend, 
  trendLabel, 
  trendUp = true, 
  subtitle 
}) {
  return (
    <div className="glass-panel rounded-lg p-5 flex flex-col gap-2 relative group hover:bg-white/10 transition-all duration-300 overflow-hidden">
      <div className={cn(
        "absolute top-0 right-0 p-4 opacity-20 group-hover:opacity-30 group-hover:scale-110 transition-all duration-500 z-0",
        iconColorClass
      )}>
        <span className="material-symbols-outlined text-[64px]">{icon}</span>
      </div>
      
      <h3 className="font-label-sm text-label-sm text-slate-300 uppercase tracking-wider relative z-10">
        {title}
      </h3>
      
      <div className="flex items-baseline gap-3 relative z-10">
        <span className="font-metric-lg text-metric-lg text-white drop-shadow-md">
          {value}
        </span>
        {trend && (
          <span className={cn(
            "font-label-sm text-label-sm flex items-center bg-black/20 px-1.5 py-0.5 rounded border backdrop-blur-sm shadow-[inset_0_1px_1px_rgba(255,255,255,0.2)]",
            trendUp 
              ? "text-success border-success/30 bg-success/10" 
              : "text-error border-error/30 bg-error/10"
          )}>
            <span className="material-symbols-outlined text-[14px]">
              {trendUp ? "trending_up" : "trending_down"}
            </span> 
            {trend}
          </span>
        )}
      </div>
      
      {(subtitle || trendLabel) && (
        <div className={cn(
          "font-label-sm text-label-sm relative z-10 flex items-center gap-1",
          trendLabel ? (trendUp ? "text-success" : "text-error") : "text-slate-300"
        )}>
          {trendLabel && (
            <span className="material-symbols-outlined text-[14px]">
              {trendUp ? "trending_up" : "trending_down"}
            </span>
          )}
          {subtitle || trendLabel}
        </div>
      )}
    </div>
  );
}
