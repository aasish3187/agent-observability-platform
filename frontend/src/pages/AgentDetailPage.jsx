import { useState, useEffect } from "react";
import { useParams, Link } from "react-router-dom";
import { api } from "../lib/api";
import StatusBadge from "../components/StatusBadge";
import KPICard from "../components/KPICard";
import LoadingSpinner from "../components/LoadingSpinner";
import DataTable from "../components/DataTable";
import ConsoleModal from "../components/ConsoleModal";

export default function AgentDetailPage() {
  const { id } = useParams();
  const [agent, setAgent] = useState(null);
  const [events, setEvents] = useState([]);
  const [metrics, setMetrics] = useState({ successRate: "N/A", avgLatency: "N/A" });
  const [loading, setLoading] = useState(true);
  const [isConsoleOpen, setIsConsoleOpen] = useState(false);
  const [isUpdatingStatus, setIsUpdatingStatus] = useState(false);

  useEffect(() => {
    const fetchAgentDetails = async () => {
      try {
        const [agentData, eventsData] = await Promise.all([
          api.get(`/agents/${id}`),
          api.get(`/events?agent_id=${id}&limit=10`)
        ]);
        
        setAgent(agentData);
        setEvents(eventsData.events || []);

        // Compute local metrics from events
        if (eventsData.events && eventsData.events.length > 0) {
          const evts = eventsData.events;
          const successful = evts.filter(e => e.status === 'success').length;
          const totalLat = evts.reduce((sum, e) => sum + (e.latency_ms || 0), 0);
          
          setMetrics({
            successRate: ((successful / evts.length) * 100).toFixed(1) + '%',
            avgLatency: (totalLat / evts.length / 1000).toFixed(2) + 's'
          });
        }
      } catch (error) {
        console.error("Failed to load agent details:", error);
      } finally {
        setLoading(false);
      }
    };
    
    if (id) {
      fetchAgentDetails();
    }
  }, [id]);

  const toggleSuspend = async () => {
    if (!agent) return;
    setIsUpdatingStatus(true);
    try {
      const newStatus = agent.status === 'suspended' ? 'healthy' : 'suspended';
      const updatedAgent = await api.patch(`/agents/${id}`, { status: newStatus });
      setAgent(updatedAgent);
    } catch (error) {
      console.error("Failed to update agent status:", error);
    } finally {
      setIsUpdatingStatus(false);
    }
  };

  if (loading) {
    return <div className="py-20"><LoadingSpinner size="lg" /></div>;
  }

  if (!agent) {
    return (
      <div className="text-center py-20">
        <h2 className="font-heading-h2 text-heading-h2 text-white mb-4">Agent Not Found</h2>
        <Link to="/catalog" className="text-primary hover:underline">Back to Catalog</Link>
      </div>
    );
  }

  return (
    <div className="flex flex-col gap-gap-section max-w-container-max mx-auto relative z-10">
      
      {/* Header Profile */}
      <div className="glass-panel p-8 rounded-2xl flex flex-col md:flex-row justify-between items-start md:items-center gap-6 relative overflow-hidden">
        <div className="absolute top-0 right-0 p-8 opacity-10 pointer-events-none">
          <span className="material-symbols-outlined text-[120px] text-primary" style={{ fontVariationSettings: "'FILL' 1" }}>
            smart_toy
          </span>
        </div>
        
        <div className="flex items-center gap-6 relative z-10 w-full md:w-auto">
          <div className="w-20 h-20 rounded-2xl glass-panel flex items-center justify-center border-primary/30 shadow-[0_0_20px_rgba(6,182,212,0.3)] shrink-0">
            <span className="material-symbols-outlined text-primary text-[40px] drop-shadow-[0_0_8px_rgba(76,215,246,0.5)]">
              smart_toy
            </span>
          </div>
          <div>
            <div className="flex items-center gap-3 mb-1">
              <h1 className="font-headline-h1 text-headline-h1 font-bold text-white tracking-tight drop-shadow-sm">{agent.name}</h1>
              <StatusBadge status={agent.status} className="shadow-[0_0_10px_rgba(0,0,0,0.2)]" />
            </div>
            <p className="font-body-md text-slate-300">
              {agent.framework} Agent • ID: <span className="font-mono-data text-slate-400">{agent.id}</span>
            </p>
          </div>
        </div>
        
        <div className="flex gap-3 relative z-10 w-full md:w-auto justify-end">
          <button 
            onClick={toggleSuspend}
            disabled={isUpdatingStatus}
            className={`px-5 py-2 rounded-xl border font-body-md transition-colors shadow-lg flex items-center gap-2 ${
              agent.status === 'suspended' 
                ? 'bg-success/10 border-success/30 text-success hover:bg-success/20' 
                : 'bg-white/5 border-white/20 text-white hover:bg-white/10'
            } disabled:opacity-50`}
          >
            <span className="material-symbols-outlined text-[20px]">
              {agent.status === 'suspended' ? 'play_arrow' : 'pause'}
            </span>
            {agent.status === 'suspended' ? 'Activate' : 'Suspend'}
          </button>
          <button 
            onClick={() => setIsConsoleOpen(true)}
            className="px-5 py-2 rounded-xl bg-primary text-on-primary font-medium hover:bg-primary-fixed transition-colors shadow-[0_0_15px_rgba(76,215,246,0.4)] flex items-center gap-2"
          >
            <span className="material-symbols-outlined text-[20px]">terminal</span>
            Console
          </button>
        </div>
      </div>

      {/* Grid Configuration & Metrics */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-gap-standard">
        {/* Settings Card */}
        <div className="glass-panel p-6 rounded-2xl flex flex-col gap-6 h-full">
          <h3 className="font-heading-h2 text-heading-h2 text-white flex items-center gap-2 border-b border-white/10 pb-4">
            <span className="material-symbols-outlined text-primary">settings</span>
            Configuration
          </h3>
          
          <div className="flex flex-col gap-5">
            <div>
              <span className="font-label-sm text-label-sm text-slate-400 uppercase tracking-wider block mb-1">Owner</span>
              <div className="flex items-center gap-2 text-white font-body-md bg-white/5 p-2 rounded-lg border border-white/5">
                <span className="material-symbols-outlined text-slate-400">person</span>
                {agent.owner_name || 'System Default'}
              </div>
            </div>
            
            <div>
              <span className="font-label-sm text-label-sm text-slate-400 uppercase tracking-wider block mb-1">Models</span>
              <div className="flex flex-wrap gap-2">
                {agent.models_used?.map((model, i) => (
                  <span key={i} className="px-3 py-1.5 rounded-md bg-primary-container/20 text-primary-fixed border border-primary-container/30 font-mono-data text-mono-data">
                    {model}
                  </span>
                ))}
              </div>
            </div>
            
            <div>
              <span className="font-label-sm text-label-sm text-slate-400 uppercase tracking-wider block mb-2">Connected Tools</span>
              <div className="flex flex-col gap-2">
                {agent.tools_used?.map((tool, i) => (
                  <div key={i} className="flex items-center justify-between p-2 rounded-md bg-white/5 border border-white/10">
                    <span className="font-mono-data text-slate-200">{tool}</span>
                    <span className="material-symbols-outlined text-success text-[18px]">check_circle</span>
                  </div>
                ))}
                {(!agent.tools_used || agent.tools_used.length === 0) && (
                  <span className="text-slate-500 italic">No tools configured</span>
                )}
              </div>
            </div>
          </div>
        </div>

        {/* Metrics Column */}
        <div className="lg:col-span-2 flex flex-col gap-gap-standard">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-gap-standard">
            <KPICard 
              title="Success Rate" 
              value={metrics.successRate} 
              icon="task_alt" 
              trend=""
              trendUp={true}
            />
            <KPICard 
              title="Avg Latency" 
              value={metrics.avgLatency} 
              icon="speed" 
              trend=""
              trendUp={false}
              iconColorClass="text-tertiary"
            />
          </div>
          
          <div className="glass-panel p-6 rounded-2xl flex flex-col gap-4 flex-1">
            <h3 className="font-heading-h2 text-heading-h2 text-white flex items-center gap-2 border-b border-white/10 pb-4">
              <span className="material-symbols-outlined text-primary">history</span>
              Recent Activity
            </h3>
            
            <DataTable 
              columns={[
                { header: "Action", accessor: "action", cell: (row) => <span className="font-mono-data">{row.action || 'invocation'}</span> },
                { header: "Status", accessor: "status", cell: (row) => <StatusBadge status={row.status} showDot={false} className="text-xs py-0.5 px-2" /> },
                { header: "Tokens", accessor: "tokens", cell: (row) => <span className="text-slate-300">{row.metrics?.total_tokens || '-'}</span> },
                { header: "Time", accessor: "timestamp", cell: (row) => <span className="text-slate-400 text-sm">{new Date(row.timestamp).toLocaleTimeString()}</span> }
              ]}
              data={events}
            />
          </div>
        </div>
      </div>

      <ConsoleModal 
        isOpen={isConsoleOpen} 
        onClose={() => setIsConsoleOpen(false)} 
        agent={agent} 
      />
    </div>
  );
}
