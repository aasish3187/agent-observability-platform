import { useState, useEffect } from "react";
import { Link } from "react-router-dom";
import { api } from "../lib/api";
import { formatCurrency } from "../lib/utils";
import StatusBadge from "../components/StatusBadge";
import LoadingSpinner from "../components/LoadingSpinner";
import NewAgentModal from "../components/NewAgentModal";

export default function AgentCatalogPage() {
  const [agents, setAgents] = useState([]);
  const [loading, setLoading] = useState(true);
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [statusFilter, setStatusFilter] = useState("");
  const [frameworkFilter, setFrameworkFilter] = useState("");

  useEffect(() => {
    const fetchAgents = async () => {
      try {
        const data = await api.get("/agents?limit=50");
        setAgents(data.agents || []);
      } catch (error) {
        console.error("Failed to load agents:", error);
      } finally {
        setLoading(false);
      }
    };
    fetchAgents();
  }, []);

  const filteredAgents = agents.filter(agent => {
    if (statusFilter && agent.status !== statusFilter) return false;
    if (frameworkFilter && agent.framework !== frameworkFilter) return false;
    return true;
  });

  return (
    <div className="max-w-container-max mx-auto flex flex-col gap-gap-section relative">
      {/* Page Header & Filters */}
      <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-gap-standard glass-panel p-6 rounded-2xl">
        <div>
          <h2 className="font-heading-h2 text-heading-h2 text-white drop-shadow-md">Agent Catalog</h2>
          <p className="font-body-md text-body-md text-slate-300 mt-1">Manage and monitor active autonomous agents across your infrastructure.</p>
        </div>
        
        <div className="flex flex-wrap gap-gap-tight w-full md:w-auto">
          <select 
            className="glass-input rounded-xl px-4 py-2 font-body-md focus-ring appearance-none pr-8"
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
          >
            <option className="bg-slate-800 text-white" value="">Status: All</option>
            <option className="bg-slate-800 text-white" value="healthy">Healthy</option>
            <option className="bg-slate-800 text-white" value="warning">Warning</option>
            <option className="bg-slate-800 text-white" value="failed">Failed</option>
            <option className="bg-slate-800 text-white" value="suspended">Suspended</option>
          </select>
          <select 
            className="glass-input rounded-xl px-4 py-2 font-body-md focus-ring appearance-none pr-8"
            value={frameworkFilter}
            onChange={(e) => setFrameworkFilter(e.target.value)}
          >
            <option className="bg-slate-800 text-white" value="">Framework: All</option>
            <option className="bg-slate-800 text-white" value="langchain">LangChain</option>
            <option className="bg-slate-800 text-white" value="autogen">Autogen</option>
            <option className="bg-slate-800 text-white" value="crewai">CrewAI</option>
            <option className="bg-slate-800 text-white" value="huggingface">Hugging Face</option>
            <option className="bg-slate-800 text-white" value="custom">Custom</option>
          </select>
          <button 
            onClick={() => setIsModalOpen(true)}
            className="bg-primary/80 backdrop-blur-md border border-primary/50 text-white font-body-md px-5 py-2 rounded-xl hover:scale-105 hover:bg-primary transition-all duration-300 flex items-center gap-2 font-medium shadow-[0_0_15px_rgba(76,215,246,0.4)]"
          >
            <span className="material-symbols-outlined text-[18px]">add</span>
            New Agent
          </button>
        </div>
      </div>

      {loading ? (
        <div className="py-20"><LoadingSpinner size="lg" /></div>
      ) : (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-gap-standard relative z-10">
          {filteredAgents.map(agent => (
            <Link 
              to={`/catalog/${agent.id}`} 
              key={agent.id}
              className="glass-panel rounded-2xl p-gap-standard flex flex-col gap-gap-standard card-hover group relative overflow-hidden"
            >
              <div className={`absolute top-0 left-0 w-full h-1 bg-gradient-to-r opacity-80 shadow-[0_0_10px_rgba(0,0,0,0.5)] ${agent.status === 'failed' ? 'from-error shadow-[0_0_10px_rgba(244,63,94,0.8)]' : agent.status === 'degraded' ? 'from-warning shadow-[0_0_10px_rgba(245,158,11,0.8)]' : 'from-success shadow-[0_0_10px_rgba(16,185,129,0.8)]'}`}></div>
              
              <div className="flex justify-between items-start relative z-10">
                <div className="flex items-center gap-3">
                  <div className="w-12 h-12 rounded-xl glass-panel flex items-center justify-center group-hover:border-primary/50 transition-colors shadow-lg">
                    <span className="material-symbols-outlined text-primary drop-shadow-[0_0_5px_rgba(76,215,246,0.5)]">
                      {agent.framework === 'langchain' ? 'memory' : agent.framework === 'autogen' ? 'group_work' : 'account_balance'}
                    </span>
                  </div>
                  <div className="overflow-hidden">
                    <h3 className="text-base text-white font-semibold tracking-wide line-clamp-2 leading-tight">{agent.name}</h3>
                    <p className="font-label-sm text-label-sm text-slate-400 truncate mt-1">Owner: {agent.owner_name || 'System'}</p>
                  </div>
                </div>
                <StatusBadge status={agent.status} className="shadow-[0_0_10px_rgba(0,0,0,0.2)] ml-2 shrink-0" />
              </div>

              <div className="grid grid-cols-2 gap-gap-tight bg-black/20 p-4 rounded-xl border border-white/5 shadow-inner relative z-10">
                <div className="flex flex-col gap-1">
                  <span className="font-label-sm text-label-sm text-slate-400 uppercase tracking-wider">Models</span>
                  <span className="font-mono-data text-mono-data text-primary-fixed drop-shadow-sm truncate">
                    {agent.models_used.length > 0 ? agent.models_used[0] : 'N/A'}
                  </span>
                </div>
                <div className="flex flex-col gap-1">
                  <span className="font-label-sm text-label-sm text-slate-400 uppercase tracking-wider">Framework</span>
                  <span className="font-mono-data text-mono-data text-tertiary-fixed-dim drop-shadow-sm truncate">
                    {agent.framework}
                  </span>
                </div>
              </div>

              <div className="relative z-10">
                <span className="font-label-sm text-label-sm text-slate-400 uppercase block mb-3 tracking-wider">Enabled Tools</span>
                <div className="flex flex-wrap gap-2">
                  {agent.tools_used.slice(0,3).map((tool, idx) => (
                    <span key={idx} className="px-2.5 py-1.5 bg-white/5 border border-white/10 rounded-lg font-mono-data text-mono-data text-slate-200 flex items-center gap-1.5 hover:bg-white/10 transition-colors">
                      <span className="material-symbols-outlined text-[16px] text-slate-400">api</span> {tool}
                    </span>
                  ))}
                  {agent.tools_used.length > 3 && (
                    <span className="px-2.5 py-1.5 bg-white/5 border border-white/10 rounded-lg font-mono-data text-mono-data text-slate-400 flex items-center">
                      +{agent.tools_used.length - 3} more
                    </span>
                  )}
                  {agent.tools_used.length === 0 && (
                    <span className="text-slate-500 font-label-sm">No tools configured</span>
                  )}
                </div>
              </div>
            </Link>
          ))}
          {filteredAgents.length === 0 && (
            <div className="col-span-full py-12 text-center text-slate-400 font-body-md glass-panel rounded-2xl">
              No agents match the selected filters.
            </div>
          )}
        </div>
      )}

      <NewAgentModal 
        isOpen={isModalOpen} 
        onClose={() => setIsModalOpen(false)} 
        onAgentCreated={(newAgent) => setAgents([newAgent, ...agents])} 
      />
    </div>
  );
}
