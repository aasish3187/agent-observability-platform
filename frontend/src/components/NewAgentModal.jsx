import { useState } from "react";
import { api } from "../lib/api";

export default function NewAgentModal({ isOpen, onClose, onAgentCreated }) {
  const [name, setName] = useState("");
  const [description, setDescription] = useState("");
  const [framework, setFramework] = useState("huggingface");
  const [model, setModel] = useState("meta-llama/Meta-Llama-3-8B-Instruct");
  const [dataClass, setDataClass] = useState("public");
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");

  if (!isOpen) return null;

  const handleSubmit = async (e) => {
    e.preventDefault();
    setSubmitting(true);
    setError("");

    try {
      const payload = {
        name,
        description,
        framework,
        models_used: [model],
        tools_used: [],
        data_classification: dataClass
      };
      
      const newAgent = await api.post("/agents", payload);
      onAgentCreated(newAgent);
      onClose();
    } catch (err) {
      setError(err.message || "Failed to create agent");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 backdrop-blur-sm p-4">
      <div className="glass-panel p-6 rounded-2xl w-full max-w-lg relative bg-slate-900 border border-white/20 shadow-2xl">
        <button 
          onClick={onClose} 
          className="absolute top-4 right-4 text-slate-400 hover:text-white"
        >
          <span className="material-symbols-outlined">close</span>
        </button>
        
        <h2 className="font-heading-h2 text-heading-h2 text-white mb-2">Deploy New Agent</h2>
        <p className="text-slate-400 mb-6 font-body-md">Configure and deploy a new autonomous agent to your workspace.</p>

        {error && (
          <div className="bg-error/20 border border-error/50 text-red-300 px-4 py-3 rounded-md text-sm mb-4">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="flex flex-col gap-4">
          <div className="flex flex-col gap-2">
            <label className="font-label-sm text-slate-300 uppercase tracking-wider">Agent Name</label>
            <input 
              required
              type="text" 
              value={name}
              onChange={e => setName(e.target.value)}
              className="glass-input w-full px-4 py-2 rounded-lg focus-ring text-white bg-black/20"
              placeholder="e.g. Sales Assistant" 
            />
          </div>

          <div className="flex flex-col gap-2">
            <label className="font-label-sm text-slate-300 uppercase tracking-wider">Description</label>
            <input 
              type="text" 
              value={description}
              onChange={e => setDescription(e.target.value)}
              className="glass-input w-full px-4 py-2 rounded-lg focus-ring text-white bg-black/20"
              placeholder="Optional description" 
            />
          </div>

          <div className="flex flex-col gap-2">
            <label className="font-label-sm text-slate-300 uppercase tracking-wider">Framework</label>
            <select 
              value={framework}
              onChange={e => setFramework(e.target.value)}
              className="glass-input w-full px-4 py-2 rounded-lg focus-ring text-white bg-black/20 appearance-none"
            >
              <option className="bg-slate-800 text-white" value="huggingface">Hugging Face</option>
              <option className="bg-slate-800 text-white" value="langchain">LangChain</option>
              <option className="bg-slate-800 text-white" value="crewai">CrewAI</option>
              <option className="bg-slate-800 text-white" value="autogen">Autogen</option>
              <option className="bg-slate-800 text-white" value="custom">Custom</option>
            </select>
          </div>

          <div className="flex flex-col gap-2">
            <label className="font-label-sm text-slate-300 uppercase tracking-wider">Model</label>
            {framework === 'huggingface' ? (
              <select 
                value={model}
                onChange={e => setModel(e.target.value)}
                className="glass-input w-full px-4 py-2 rounded-lg focus-ring text-white bg-black/20 appearance-none"
              >
                <option className="bg-slate-800 text-white" value="meta-llama/Meta-Llama-3-8B-Instruct">Meta Llama 3 8B</option>
                <option className="bg-slate-800 text-white" value="mistralai/Mistral-7B-Instruct-v0.2">Mistral 7B Instruct</option>
                <option className="bg-slate-800 text-white" value="Qwen/Qwen1.5-14B-Chat">Qwen 1.5 14B Chat</option>
              </select>
            ) : (
              <input 
                type="text" 
                value={model}
                onChange={e => setModel(e.target.value)}
                className="glass-input w-full px-4 py-2 rounded-lg focus-ring text-white bg-black/20"
                placeholder="e.g. gpt-4" 
              />
            )}
          </div>

          <div className="flex flex-col gap-2">
            <label className="font-label-sm text-slate-300 uppercase tracking-wider">Data Classification</label>
            <select 
              value={dataClass}
              onChange={e => setDataClass(e.target.value)}
              className="glass-input w-full px-4 py-2 rounded-lg focus-ring text-white bg-black/20 appearance-none"
            >
              <option className="bg-slate-800 text-white" value="public">Public</option>
              <option className="bg-slate-800 text-white" value="internal">Internal</option>
              <option className="bg-slate-800 text-white" value="confidential">Confidential</option>
              <option className="bg-slate-800 text-white" value="restricted">Restricted</option>
            </select>
          </div>

          <div className="mt-6 flex justify-end gap-3">
            <button 
              type="button" 
              onClick={onClose}
              className="px-4 py-2 rounded-lg border border-white/20 text-white hover:bg-white/10 transition-colors"
            >
              Cancel
            </button>
            <button 
              type="submit" 
              disabled={submitting}
              className="px-4 py-2 rounded-lg bg-primary text-slate-900 font-semibold hover:bg-primary/90 transition-colors shadow-[0_0_10px_rgba(76,215,246,0.3)] disabled:opacity-50"
            >
              {submitting ? "Deploying..." : "Deploy Agent"}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
