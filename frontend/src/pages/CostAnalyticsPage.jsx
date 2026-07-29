import { useState, useEffect } from "react";
import { api } from "../lib/api";
import { formatCurrency } from "../lib/utils";
import KPICard from "../components/KPICard";
import LoadingSpinner from "../components/LoadingSpinner";
import DataTable from "../components/DataTable";

export default function CostAnalyticsPage() {
  const [costData, setCostData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchCostData = async () => {
      try {
        const data = await api.get("/cost/summary?period=30d");
        setCostData(data);
      } catch (error) {
        console.error("Failed to load cost data:", error);
      } finally {
        setLoading(false);
      }
    };
    fetchCostData();
  }, []);

  if (loading) {
    return <div className="py-20"><LoadingSpinner size="lg" /></div>;
  }

  const breakdownData = costData?.breakdown ? Object.entries(costData.breakdown).map(([model, cost]) => ({
    model,
    cost
  })) : [];

  return (
    <div className="flex flex-col gap-gap-section max-w-container-max mx-auto">
      <div className="flex flex-col gap-2">
        <h1 className="font-headline-h1 text-headline-h1 text-white font-bold drop-shadow-sm">Cost Analytics</h1>
        <p className="text-slate-400">Track and optimize your LLM API spending across the fleet.</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-gap-standard">
        <KPICard 
          title="Total Spend (30d)" 
          value={formatCurrency(costData?.total_cost)} 
          icon="account_balance_wallet" 
        />
        <KPICard 
          title="Budget Utilization" 
          value="45%" 
          icon="pie_chart" 
          iconColorClass="text-warning"
        />
        <KPICard 
          title="Forecast (EOM)" 
          value={formatCurrency((costData?.total_cost || 0) * 1.5)} 
          icon="trending_up" 
          iconColorClass="text-tertiary"
        />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-gap-standard">
        <div className="glass-panel p-6 rounded-2xl flex flex-col gap-4">
          <h3 className="font-heading-h2 text-heading-h2 text-white border-b border-white/10 pb-4">Spend by Model</h3>
          <DataTable 
            columns={[
              { header: "Model", accessor: "model", cell: (row) => <span className="font-mono-data text-primary">{row.model}</span> },
              { header: "Cost", accessor: "cost", cell: (row) => <span className="text-slate-200 font-medium">{formatCurrency(row.cost)}</span> }
            ]}
            data={breakdownData.sort((a, b) => b.cost - a.cost)}
          />
        </div>

        <div className="glass-panel p-6 rounded-2xl flex flex-col gap-4">
          <h3 className="font-heading-h2 text-heading-h2 text-white border-b border-white/10 pb-4">Budget Alerts</h3>
          <div className="flex flex-col gap-3">
            <div className="p-4 rounded-xl bg-warning/10 border border-warning/30 flex items-start gap-3">
              <span className="material-symbols-outlined text-warning mt-0.5">warning</span>
              <div>
                <h4 className="text-amber-300 font-semibold mb-1">GPT-4 Usage Spike</h4>
                <p className="text-slate-300 text-sm">Agent "Data-Analyzer-01" has consumed $45 in the last 2 hours. Consider throttling.</p>
              </div>
            </div>
            <div className="p-4 rounded-xl bg-white/5 border border-white/10 flex items-start gap-3 opacity-70">
              <span className="material-symbols-outlined text-slate-400 mt-0.5">check_circle</span>
              <div>
                <h4 className="text-slate-200 font-semibold mb-1">Monthly Budget on track</h4>
                <p className="text-slate-400 text-sm">You are currently projected to end the month 15% under budget.</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
