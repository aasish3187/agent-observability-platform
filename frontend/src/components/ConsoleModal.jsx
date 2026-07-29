import { useState, useEffect, useRef } from 'react';
import { getWebSocket } from '../lib/ws';
import { useAuth } from '../lib/auth';

export default function ConsoleModal({ isOpen, onClose, agent }) {
  const [logs, setLogs] = useState([]);
  const logsEndRef = useRef(null);
  const { user } = useAuth();

  useEffect(() => {
    if (!isOpen || !agent || !user?.workspace_id) return;

    // Add initial connection message
    setLogs([
      { type: 'system', message: `Connected to console for ${agent.name} (${agent.id})`, timestamp: new Date() }
    ]);

    const handleEvent = (event) => {
      if (event.agent_id === agent.id) {
        setLogs(prev => [...prev, {
          type: 'event',
          status: event.status,
          message: `[${event.model}] ${event.action || 'Invoked'} - Latency: ${event.latency_ms}ms`,
          timestamp: new Date(event.timestamp)
        }]);
      }
    };

    const ws = getWebSocket(user.workspace_id);
    const cleanup = ws.subscribe('event', handleEvent);

    return cleanup;
  }, [isOpen, agent, user?.workspace_id]);

  useEffect(() => {
    // Auto-scroll to bottom
    if (logsEndRef.current) {
      logsEndRef.current.scrollIntoView({ behavior: 'smooth' });
    }
  }, [logs]);

  if (!isOpen || !agent) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/60 backdrop-blur-sm">
      <div className="w-full max-w-4xl bg-surface border border-white/10 rounded-2xl shadow-2xl overflow-hidden flex flex-col" style={{ height: '70vh' }}>
        
        {/* Header */}
        <div className="flex items-center justify-between p-4 border-b border-white/10 bg-white/5">
          <div className="flex items-center gap-3">
            <span className="material-symbols-outlined text-primary">terminal</span>
            <h2 className="font-heading-h3 text-white font-semibold">Live Console: {agent.name}</h2>
          </div>
          <button 
            onClick={onClose}
            className="p-2 text-slate-400 hover:text-white rounded-lg hover:bg-white/10 transition-colors"
          >
            <span className="material-symbols-outlined text-[20px]">close</span>
          </button>
        </div>

        {/* Terminal Body */}
        <div className="flex-1 p-6 bg-[#0f172a] overflow-y-auto font-mono-data text-sm">
          {logs.map((log, index) => (
            <div key={index} className="mb-2 flex items-start gap-3">
              <span className="text-slate-500 shrink-0 select-none">
                {log.timestamp.toLocaleTimeString()}
              </span>
              
              {log.type === 'system' ? (
                <span className="text-tertiary">{log.message}</span>
              ) : (
                <div className="flex gap-2">
                  <span className={`
                    ${log.status === 'success' ? 'text-success' : ''}
                    ${log.status === 'error' ? 'text-error' : ''}
                    ${log.status === 'blocked' ? 'text-warning' : ''}
                  `}>
                    [{log.status.toUpperCase()}]
                  </span>
                  <span className="text-slate-300">{log.message}</span>
                </div>
              )}
            </div>
          ))}
          <div ref={logsEndRef} />
        </div>
        
        {/* Footer input (dummy) */}
        <div className="p-4 border-t border-white/10 bg-[#0f172a] flex items-center gap-2 text-slate-400 font-mono-data">
          <span className="text-primary">$</span>
          <input 
            type="text" 
            className="flex-1 bg-transparent border-none outline-none text-slate-300 placeholder:text-slate-600 font-mono-data text-sm focus:ring-0" 
            placeholder="Type a command (Read-only mode)..."
            disabled
          />
        </div>
      </div>
    </div>
  );
}
