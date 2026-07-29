import { useState, useEffect } from "react";
import { api } from "../lib/api";
import StatusBadge from "../components/StatusBadge";
import LoadingSpinner from "../components/LoadingSpinner";
import DataTable from "../components/DataTable";
import NewPolicyModal from "../components/NewPolicyModal";

export default function SecurityPoliciesPage() {
  const [policies, setPolicies] = useState([]);
  const [loading, setLoading] = useState(true);
  const [isNewPolicyModalOpen, setIsNewPolicyModalOpen] = useState(false);
  const [isDeleting, setIsDeleting] = useState(false);

  useEffect(() => {
    const fetchPolicies = async () => {
      try {
        const data = await api.get("/policies?limit=100");
        setPolicies(data.policies || []);
      } catch (error) {
        console.error("Failed to load policies:", error);
      } finally {
        setLoading(false);
      }
    };
    fetchPolicies();
  }, []);

  const handleDelete = async (policyId) => {
    if (!window.confirm("Are you sure you want to delete this policy?")) return;
    
    try {
      setIsDeleting(true);
      await api.delete(`/policies/${policyId}`);
      setPolicies(prev => prev.filter(p => p.id !== policyId));
    } catch (error) {
      console.error("Failed to delete policy:", error);
      alert("Failed to delete policy.");
    } finally {
      setIsDeleting(false);
    }
  };

  const handlePolicyCreated = (newPolicy) => {
    setPolicies([newPolicy, ...policies]);
  };

  return (
    <div className="flex flex-col gap-gap-section max-w-container-max mx-auto">
      <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-4">
        <div>
          <h1 className="font-headline-h1 text-headline-h1 text-white font-bold drop-shadow-sm">Security & Policies</h1>
          <p className="text-slate-400 mt-1">Manage guardrails and compliance rules for your agent fleet.</p>
        </div>
        <button 
          onClick={() => setIsNewPolicyModalOpen(true)}
          className="bg-primary text-on-primary font-medium px-4 py-2 rounded-xl flex items-center gap-2 hover:bg-primary/90 transition-colors shadow-[0_0_15px_rgba(76,215,246,0.3)]"
        >
          <span className="material-symbols-outlined text-[18px]">add</span>
          New Policy
        </button>
      </div>

      <div className="glass-panel p-6 rounded-2xl flex flex-col gap-4">
        {loading ? (
          <div className="py-10"><LoadingSpinner /></div>
        ) : (
          <DataTable 
            columns={[
              { header: "Policy Name", accessor: "name", cell: (row) => <span className="font-semibold text-slate-200">{row.name}</span> },
              { header: "Type", accessor: "type", cell: (row) => <span className="font-mono-data text-tertiary px-2 py-1 bg-tertiary/10 rounded">{row.type}</span> },
              { header: "Action", accessor: "action", cell: (row) => (
                <span className={`uppercase text-xs px-2 py-1 rounded border ${row.action === 'block' ? 'bg-error/20 text-red-300 border-error/30' : 'bg-warning/20 text-amber-300 border-warning/30'}`}>
                  {row.action}
                </span>
              )},
              { header: "Status", accessor: "is_active", cell: (row) => <StatusBadge status={row.is_active ? 'active' : 'disabled'} showDot={false} /> },
              { header: "Last Modified", accessor: "updated_at", cell: (row) => <span className="text-slate-400 text-sm">{new Date(row.updated_at).toLocaleDateString()}</span> },
              { header: "", accessor: "actions", cell: (row) => (
                <div className="flex justify-end gap-2">
                  <button className="p-1.5 text-slate-400 hover:text-white rounded hover:bg-white/10 transition-colors">
                    <span className="material-symbols-outlined text-[18px]">edit</span>
                  </button>
                  <button 
                    onClick={() => handleDelete(row.id)}
                    disabled={isDeleting}
                    className="p-1.5 text-slate-400 hover:text-error rounded hover:bg-white/10 transition-colors disabled:opacity-50"
                  >
                    <span className="material-symbols-outlined text-[18px]">delete</span>
                  </button>
                </div>
              )}
            ]}
            data={policies}
          />
        )}
      </div>

      <NewPolicyModal 
        isOpen={isNewPolicyModalOpen}
        onClose={() => setIsNewPolicyModalOpen(false)}
        onCreated={handlePolicyCreated}
      />
    </div>
  );
}
