import { useState } from 'react';
import { api } from '../lib/api';

export default function NewPolicyModal({ isOpen, onClose, onCreated }) {
  const [formData, setFormData] = useState({
    name: '',
    description: '',
    type: 'custom',
    action: 'block'
  });
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState('');

  if (!isOpen) return null;

  const handleSubmit = async (e) => {
    e.preventDefault();
    setIsSubmitting(true);
    setError('');

    try {
      const payload = {
        name: formData.name,
        description: formData.description,
        type: formData.type,
        action: formData.action,
        allowed_models: [],
        allowed_tools: [],
        allowed_data_sources: []
      };

      const newPolicy = await api.post('/policies', payload);
      onCreated(newPolicy);
      onClose();
    } catch (err) {
      setError(err.message || 'Failed to create policy');
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/60 backdrop-blur-sm">
      <div className="w-full max-w-lg bg-surface border border-white/10 rounded-2xl shadow-2xl overflow-hidden flex flex-col">
        
        <div className="flex items-center justify-between p-6 border-b border-white/10 bg-white/5">
          <div className="flex items-center gap-3">
            <span className="material-symbols-outlined text-primary">gavel</span>
            <h2 className="font-heading-h3 text-white font-semibold">New Security Policy</h2>
          </div>
          <button 
            onClick={onClose}
            className="p-2 text-slate-400 hover:text-white rounded-lg hover:bg-white/10 transition-colors"
          >
            <span className="material-symbols-outlined text-[20px]">close</span>
          </button>
        </div>

        <div className="p-6">
          {error && (
            <div className="mb-4 p-3 rounded-lg bg-error/20 border border-error/30 text-red-200 text-sm">
              {error}
            </div>
          )}
          
          <form id="policy-form" onSubmit={handleSubmit} className="flex flex-col gap-5">
            <div>
              <label className="block text-sm font-medium text-slate-300 mb-1">Policy Name</label>
              <input 
                type="text" 
                required
                value={formData.name}
                onChange={e => setFormData({...formData, name: e.target.value})}
                className="w-full bg-white/5 border border-white/10 rounded-xl px-4 py-2 text-white focus:outline-none focus:border-primary/50 focus:ring-1 focus:ring-primary/50"
                placeholder="e.g., Strict PII Protection"
              />
            </div>
            
            <div>
              <label className="block text-sm font-medium text-slate-300 mb-1">Description</label>
              <textarea 
                required
                value={formData.description}
                onChange={e => setFormData({...formData, description: e.target.value})}
                className="w-full bg-white/5 border border-white/10 rounded-xl px-4 py-2 text-white focus:outline-none focus:border-primary/50 focus:ring-1 focus:ring-primary/50 resize-none h-24"
                placeholder="Describe what this policy enforces..."
              />
            </div>
            
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-slate-300 mb-1">Type</label>
                <select 
                  value={formData.type}
                  onChange={e => setFormData({...formData, type: e.target.value})}
                  className="w-full bg-[#1e293b] border border-white/10 rounded-xl px-4 py-2 text-white focus:outline-none focus:border-primary/50"
                >
                  <option value="custom">Custom Rule</option>
                  <option value="cost_limit">Cost Limit</option>
                  <option value="data_access">Data Access</option>
                </select>
              </div>
              
              <div>
                <label className="block text-sm font-medium text-slate-300 mb-1">Enforcement Action</label>
                <select 
                  value={formData.action}
                  onChange={e => setFormData({...formData, action: e.target.value})}
                  className="w-full bg-[#1e293b] border border-white/10 rounded-xl px-4 py-2 text-white focus:outline-none focus:border-primary/50"
                >
                  <option value="block">Block Execution</option>
                  <option value="warn">Warn & Allow</option>
                  <option value="notify">Notify Only</option>
                </select>
              </div>
            </div>
          </form>
        </div>
        
        <div className="p-4 border-t border-white/10 bg-white/5 flex justify-end gap-3">
          <button 
            type="button"
            onClick={onClose}
            className="px-4 py-2 rounded-xl text-slate-300 hover:text-white hover:bg-white/5 font-medium transition-colors"
          >
            Cancel
          </button>
          <button 
            type="submit"
            form="policy-form"
            disabled={isSubmitting}
            className="px-6 py-2 rounded-xl bg-primary text-on-primary font-medium hover:bg-primary-fixed transition-colors shadow-[0_0_15px_rgba(76,215,246,0.3)] disabled:opacity-50"
          >
            {isSubmitting ? 'Creating...' : 'Create Policy'}
          </button>
        </div>
      </div>
    </div>
  );
}
