import { NavLink } from "react-router-dom";
import { cn } from "../lib/utils";

const NAV_ITEMS = [
  { icon: "dashboard", label: "Dashboard", to: "/", end: true },
  { icon: "smart_toy", label: "Agent Catalog", to: "/catalog" },
  { icon: "payments", label: "Cost Analytics", to: "/cost" },
  { icon: "policy", label: "Security & Policies", to: "/policies" },
  { icon: "notifications_active", label: "Alerts", to: "/alerts" },
];

export default function Sidebar() {
  return (
    <aside className="hidden md:flex flex-col h-[calc(100vh-2rem)] md:h-[calc(100vh-3rem)] max-h-[800px] my-auto sticky left-0 w-sidebar-expanded glass-panel-heavy rounded-3xl border-white/10 border py-6 gap-standard z-40 shrink-0">
      <div className="px-gap-standard mb-4 flex items-center gap-3 relative z-10">
        <div className="w-8 h-8 rounded glass-panel flex items-center justify-center border border-primary/30 shadow-[0_0_15px_rgba(6,182,212,0.3)]">
          <span className="material-symbols-outlined text-primary text-sm" style={{ fontVariationSettings: "'FILL' 1" }}>
            hub
          </span>
        </div>
        <div className="flex flex-col overflow-hidden">
          <span className="font-subheading-h3 text-subheading-h3 font-bold text-primary truncate drop-shadow-[0_0_8px_rgba(76,215,246,0.5)]">
            Agent Genome
          </span>
          <span className="font-label-sm text-label-sm text-slate-300 truncate">
            Enterprise Observability
          </span>
        </div>
      </div>

      <nav className="flex-1 flex flex-col gap-1 px-3 relative z-10">
        {NAV_ITEMS.map((item) => (
          <NavLink
            key={item.to}
            to={item.to}
            end={item.end}
            className={({ isActive }) =>
              cn(
                "flex items-center gap-3 px-3 py-2 rounded-md transition-all duration-200 ease-in-out active:scale-95 group",
                isActive
                  ? "glass-panel text-white border-r-2 border-primary shadow-[inset_0_0_20px_rgba(6,182,212,0.15)]"
                  : "text-slate-300 hover:text-white hover:bg-white/10 hover:-translate-y-0.5 hover:shadow-lg hover:shadow-black/20"
              )
            }
          >
            {({ isActive }) => (
              <>
                <span
                  className={cn(
                    "material-symbols-outlined text-[20px] transition-colors",
                    isActive ? "text-primary" : "group-hover:text-primary"
                  )}
                  style={isActive ? { fontVariationSettings: "'FILL' 1" } : {}}
                >
                  {item.icon}
                </span>
                <span className={cn("font-body-md text-body-md", isActive && "font-medium")}>
                  {item.label}
                </span>
              </>
            )}
          </NavLink>
        ))}

        <div className="mt-auto relative z-10">
          <NavLink
            to="/settings"
            className={({ isActive }) =>
              cn(
                "w-full flex items-center gap-3 px-3 py-2 rounded-md transition-all duration-200 ease-in-out active:scale-95 group",
                isActive
                  ? "glass-panel text-white border-r-2 border-primary shadow-[inset_0_0_20px_rgba(6,182,212,0.15)]"
                  : "text-slate-300 hover:text-white hover:bg-white/10"
              )
            }
          >
            {({ isActive }) => (
              <>
                <span
                  className={cn(
                    "material-symbols-outlined text-[20px] transition-colors",
                    isActive ? "text-primary" : "group-hover:text-primary"
                  )}
                  style={isActive ? { fontVariationSettings: "'FILL' 1" } : {}}
                >
                  settings
                </span>
                <span className={cn("font-body-md text-body-md", isActive && "font-medium")}>
                  Settings
                </span>
              </>
            )}
          </NavLink>
        </div>
      </nav>
    </aside>
  );
}
