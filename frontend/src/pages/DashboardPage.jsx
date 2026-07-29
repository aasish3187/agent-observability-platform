import { useState, useEffect } from "react";
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Filler,
  Legend,
} from 'chart.js';
import { Line } from 'react-chartjs-2';
import { api } from "../lib/api";
import { formatCurrency, timeAgo } from "../lib/utils";
import KPICard from "../components/KPICard";
import StatusBadge from "../components/StatusBadge";
import LoadingSpinner from "../components/LoadingSpinner";
import { getWebSocket } from "../lib/ws";
import { useAuth } from "../lib/auth";

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Filler,
  Legend
);

export default function DashboardPage() {
  const { user } = useAuth();
  const [metrics, setMetrics] = useState(null);
  const [charts, setCharts] = useState(null);
  const [agents, setAgents] = useState([]);
  const [events, setEvents] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchDashboardData = async () => {
      try {
        const [metricsRes, agentsRes, eventsRes] = await Promise.all([
          api.get("/dashboard/metrics?period=24h"),
          api.get("/agents?limit=50"),
          api.get("/events?limit=5"),
        ]);
        
        setMetrics(metricsRes.metrics);
        setCharts(metricsRes.charts);
        setAgents(agentsRes.agents || []);
        setEvents(eventsRes.events || []);
      } catch (error) {
        console.error("Failed to load dashboard data:", error);
      } finally {
        setLoading(false);
      }
    };

    fetchDashboardData();
  }, []);

  // Listen for realtime events
  useEffect(() => {
    if (!user?.workspace_id) return;
    
    const ws = getWebSocket(user.workspace_id);
    const cleanup = ws.subscribe("event", (newEvent) => {
      setEvents(prev => [newEvent, ...prev].slice(0, 5));
    });
    
    return cleanup;
  }, [user?.workspace_id]);

  if (loading) {
    return <div className="h-full flex items-center justify-center"><LoadingSpinner size="lg" /></div>;
  }

  // Chart configuration
  const chartData = {
    labels: charts?.activity_timeline?.map(t => new Date(t.date).toLocaleDateString(undefined, { month: 'short', day: 'numeric' })) || [],
    datasets: [
      {
        label: 'Calls',
        data: charts?.activity_timeline?.map(t => t.count) || [],
        fill: true,
        borderColor: '#4cd7f6', // primary
        backgroundColor: 'rgba(76, 215, 246, 0.2)',
        tension: 0.4,
      }
    ],
  };

  const chartOptions = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: { display: false },
      tooltip: {
        mode: 'index',
        intersect: false,
        backgroundColor: 'rgba(15, 20, 35, 0.9)',
        titleColor: '#fff',
        bodyColor: '#cbd5e1',
        borderColor: 'rgba(255,255,255,0.1)',
        borderWidth: 1,
      },
    },
    scales: {
      x: {
        grid: { color: 'rgba(255, 255, 255, 0.05)' },
        ticks: { color: '#869397' }
      },
      y: {
        grid: { color: 'rgba(255, 255, 255, 0.05)' },
        ticks: { color: '#869397' }
      }
    },
  };

  // Agent bucketing
  const healthyAgents = agents.filter(a => ['active', 'healthy'].includes(a.status));
  const degradedAgents = agents.filter(a => a.status === 'degraded');
  const failedAgents = agents.filter(a => ['failed', 'error'].includes(a.status));

  return (
    <div className="flex flex-col gap-gap-section relative z-10 max-w-container-max mx-auto">
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
        <h2 className="font-heading-h2 text-heading-h2 text-white drop-shadow-sm">Fleet Overview</h2>
        <div className="flex items-center gap-2 glass-panel rounded-md p-1">
          <span className="font-label-sm text-label-sm text-slate-400 uppercase tracking-wider px-2">Last 24 Hours</span>
          <button className="px-3 py-1.5 rounded bg-white/10 text-white font-label-sm text-label-sm transition-colors flex items-center gap-2 border border-white/10 hover:bg-white/20">
            <span className="material-symbols-outlined text-[16px]">calendar_today</span>
            Filter
          </button>
        </div>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-gap-standard">
        <KPICard 
          title="Total Agents" 
          value={metrics?.total_agents || 0} 
          icon="smart_toy" 
          subtitle="+12 since yesterday" 
        />
        <KPICard 
          title="Total Invocations" 
          value={(metrics?.total_invocations || 0).toLocaleString()} 
          icon="bolt" 
          iconColorClass="text-success"
          trend="5.2%"
          trendUp={true}
          trendLabel="vs yesterday"
        />
        <KPICard 
          title="Blocked Actions" 
          value={metrics?.blocked_actions || 0} 
          icon="gavel" 
          iconColorClass="text-warning"
          subtitle="Policy interventions"
        />
        <KPICard 
          title="Total Cost" 
          value={formatCurrency(metrics?.total_cost || 0)} 
          icon="payments" 
          iconColorClass="text-error"
          trend="2.1%"
          trendUp={false}
          trendLabel="vs avg"
        />
      </div>

      {/* Main Grid Area */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-gap-section relative z-10">
        
        {/* Activity Chart & Agent Status (Takes up 2 columns) */}
        <div className="lg:col-span-2 flex flex-col gap-gap-section">
          
          <div className="glass-panel rounded-lg p-5 flex flex-col gap-4 relative z-10">
            <div className="flex items-center justify-between relative z-10">
              <h3 className="font-subheading-h3 text-subheading-h3 text-white drop-shadow-sm">Activity Timeline</h3>
            </div>
            <div className="h-64 w-full relative z-10">
              {charts?.activity_timeline?.length > 0 ? (
                <Line data={chartData} options={chartOptions} />
              ) : (
                <div className="w-full h-full flex items-center justify-center text-slate-500 font-body-md border border-white/5 rounded bg-black/20">
                  No activity data in the selected period
                </div>
              )}
            </div>
          </div>

          {/* Agent Status Grid */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-gap-standard">
            
            {/* Healthy List */}
            <div className="glass-panel rounded-lg p-5 flex flex-col gap-4 hover:bg-white/5 transition-all">
              <h3 className="font-subheading-h3 text-subheading-h3 flex items-center gap-2 text-white drop-shadow-sm">
                <span className="w-2 h-2 rounded-full bg-success shadow-[0_0_8px_rgba(16,185,129,0.8)]"></span> Healthy Top
              </h3>
              <div className="flex flex-col gap-2">
                {healthyAgents.slice(0,3).map(agent => (
                  <div key={agent.id} className="flex justify-between items-center p-2 rounded-md bg-white/5 border border-white/10 hover:bg-white/10 transition-colors shadow-[inset_0_1px_1px_rgba(255,255,255,0.1)]">
                    <span className="font-mono-data text-mono-data text-slate-200 truncate pr-2">{agent.name}</span>
                    <StatusBadge status="OK" className="text-xs px-1.5 py-0.5" showDot={false} />
                  </div>
                ))}
                {healthyAgents.length === 0 && <span className="text-slate-500 text-sm">None</span>}
              </div>
            </div>

            {/* Degraded List */}
            <div className="glass-panel rounded-lg p-5 flex flex-col gap-4 hover:bg-white/5 transition-all">
              <h3 className="font-subheading-h3 text-subheading-h3 flex items-center gap-2 text-white drop-shadow-sm">
                <span className="w-2 h-2 rounded-full bg-warning shadow-[0_0_8px_rgba(245,158,11,0.8)]"></span> Degraded
              </h3>
              <div className="flex flex-col gap-2">
                {degradedAgents.slice(0,3).map(agent => (
                  <div key={agent.id} className="flex justify-between items-center p-2 rounded-md bg-white/5 border border-white/10 hover:bg-white/10 transition-colors shadow-[inset_0_1px_1px_rgba(255,255,255,0.1)]">
                    <span className="font-mono-data text-mono-data text-slate-200 truncate pr-2">{agent.name}</span>
                    <StatusBadge status="SLOW" className="text-xs px-1.5 py-0.5" showDot={false} />
                  </div>
                ))}
                {degradedAgents.length === 0 && <span className="text-slate-500 text-sm">None</span>}
              </div>
            </div>

            {/* Failed List */}
            <div className="glass-panel rounded-lg p-5 flex flex-col gap-4 hover:bg-white/5 transition-all">
              <h3 className="font-subheading-h3 text-subheading-h3 flex items-center gap-2 text-white drop-shadow-sm">
                <span className="w-2 h-2 rounded-full bg-error shadow-[0_0_8px_rgba(244,63,94,0.8)]"></span> Failed
              </h3>
              <div className="flex flex-col gap-2">
                {failedAgents.slice(0,3).map(agent => (
                  <div key={agent.id} className="flex justify-between items-center p-2 rounded-md bg-white/5 border border-white/10 hover:bg-white/10 transition-colors shadow-[inset_0_1px_1px_rgba(255,255,255,0.1)]">
                    <span className="font-mono-data text-mono-data text-red-300 truncate pr-2">{agent.name}</span>
                    <StatusBadge status="ERR" className="text-xs px-1.5 py-0.5 bg-error/20 text-red-300 border-error/30" showDot={false} />
                  </div>
                ))}
                {failedAgents.length === 0 && <span className="text-slate-500 text-sm">None</span>}
              </div>
            </div>

          </div>
        </div>

        {/* Recent Events Feed */}
        <div className="glass-panel rounded-lg p-5 flex flex-col gap-4 relative z-10">
          <div className="flex items-center justify-between border-b border-white/10 pb-3">
            <h3 className="font-subheading-h3 text-subheading-h3 text-white drop-shadow-sm">Recent Events</h3>
            <button className="text-primary hover:text-white font-label-sm text-label-sm transition-colors px-2 py-1 rounded hover:bg-white/10">View All</button>
          </div>
          
          <div className="flex flex-col gap-0 relative">
            <div className="absolute left-[11px] top-2 bottom-2 w-px bg-white/10 z-0 shadow-[0_0_5px_rgba(255,255,255,0.05)]"></div>
            
            {events.map((evt) => {
              const isBlocked = evt.status === "blocked";
              const isError = evt.status === "error";
              let iconColor = "bg-primary shadow-[0_0_5px_rgba(76,215,246,0.8)]";
              let borderColor = "border-primary shadow-[0_0_10px_rgba(76,215,246,0.3)]";
              
              if (isError) {
                iconColor = "bg-error shadow-[0_0_5px_rgba(244,63,94,0.8)]";
                borderColor = "border-error shadow-[0_0_10px_rgba(244,63,94,0.3)]";
              } else if (isBlocked) {
                iconColor = "bg-warning shadow-[0_0_5px_rgba(245,158,11,0.8)]";
                borderColor = "border-warning shadow-[0_0_10px_rgba(245,158,11,0.3)]";
              }

              return (
                <div key={evt.id} className="flex gap-4 py-3 relative z-10 group">
                  <div className={`w-6 h-6 rounded-full glass-panel border ${borderColor} flex-shrink-0 flex items-center justify-center mt-0.5 group-hover:scale-110 transition-transform bg-slate-900`}>
                    <div className={`w-2 h-2 rounded-full ${iconColor}`}></div>
                  </div>
                  <div className="flex flex-col">
                    <p className="font-body-md text-slate-200">
                      <span className="font-mono-data text-primary">{evt.agent_name || 'Agent'}</span>
                      {isBlocked ? " was blocked: " : isError ? " encountered an error" : " ran a task"}
                      {isBlocked && <span className="text-amber-400"> {evt.flagged_reason}</span>}
                    </p>
                    <span className="font-label-sm text-slate-400 mt-1">{timeAgo(evt.timestamp)}</span>
                  </div>
                </div>
              );
            })}
            
            {events.length === 0 && (
              <div className="py-4 text-center text-slate-500 font-body-md">No recent events</div>
            )}
          </div>
        </div>

      </div>
    </div>
  );
}
