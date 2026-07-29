import React, { useState } from "react";

export default function SettingsPage() {
  const [activeTab, setActiveTab] = useState("api_keys");
  const [theme, setTheme] = useState(
    document.documentElement.classList.contains('light') ? 'light' : 'dark'
  );

  const handleThemeChange = (newTheme) => {
    setTheme(newTheme);
    if (newTheme === 'light') {
      document.documentElement.classList.add('light');
    } else {
      document.documentElement.classList.remove('light');
    }
    localStorage.setItem('theme', newTheme);
  };

  return (
    <div className="flex flex-col gap-gap-section animate-fade-in pb-12 w-full max-w-7xl mx-auto h-full">
      <header className="flex flex-col md:flex-row md:items-end justify-between gap-4 mt-6">
        <div>
          <h1 className="font-headline-h1 text-headline-h1 font-bold text-white tracking-tight drop-shadow-md">
            Settings
          </h1>
          <p className="font-body-md text-body-md text-slate-400 mt-2 max-w-2xl">
            Configure global settings, API keys, and workspace preferences.
          </p>
        </div>
      </header>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Settings Navigation/Sidebar - Mobile responsive */}
        <div className="lg:col-span-1 space-y-2">
          <button 
            onClick={() => setActiveTab("api_keys")}
            className={`w-full text-left px-4 py-3 rounded-md transition-colors flex items-center justify-between group ${
              activeTab === "api_keys" 
                ? "glass-panel border-l-2 border-primary text-white font-medium shadow-[inset_0_0_20px_rgba(6,182,212,0.15)]" 
                : "text-slate-300 hover:text-white hover:bg-white/5"
            }`}
          >
            <div className="flex items-center gap-3">
              <span className={`material-symbols-outlined text-[20px] ${activeTab === "api_keys" ? "text-primary" : "text-slate-400 group-hover:text-primary transition-colors"}`} style={activeTab === "api_keys" ? { fontVariationSettings: "'FILL' 1" } : {}}>key</span>
              <span>API Keys & Access</span>
            </div>
          </button>
          
          <button 
            onClick={() => setActiveTab("workspace")}
            className={`w-full text-left px-4 py-3 rounded-md transition-colors flex items-center justify-between group ${
              activeTab === "workspace" 
                ? "glass-panel border-l-2 border-primary text-white font-medium shadow-[inset_0_0_20px_rgba(6,182,212,0.15)]" 
                : "text-slate-300 hover:text-white hover:bg-white/5"
            }`}
          >
            <div className="flex items-center gap-3">
              <span className={`material-symbols-outlined text-[20px] ${activeTab === "workspace" ? "text-primary" : "text-slate-400 group-hover:text-primary transition-colors"}`} style={activeTab === "workspace" ? { fontVariationSettings: "'FILL' 1" } : {}}>manage_accounts</span>
              <span>Workspace</span>
            </div>
          </button>
          
          <button 
            onClick={() => setActiveTab("appearance")}
            className={`w-full text-left px-4 py-3 rounded-md transition-colors flex items-center justify-between group ${
              activeTab === "appearance" 
                ? "glass-panel border-l-2 border-primary text-white font-medium shadow-[inset_0_0_20px_rgba(6,182,212,0.15)]" 
                : "text-slate-300 hover:text-white hover:bg-white/5"
            }`}
          >
            <div className="flex items-center gap-3">
              <span className={`material-symbols-outlined text-[20px] ${activeTab === "appearance" ? "text-primary" : "text-slate-400 group-hover:text-primary transition-colors"}`} style={activeTab === "appearance" ? { fontVariationSettings: "'FILL' 1" } : {}}>palette</span>
              <span>Appearance</span>
            </div>
          </button>
        </div>

        {/* Settings Content Area */}
        <div className="lg:col-span-2 space-y-6">
          <div className="glass-panel-heavy rounded-xl p-6 border border-white/10 shadow-[0_4px_24px_-8px_rgba(0,0,0,0.5)] animate-fade-in min-h-[400px]">
            
            {activeTab === "api_keys" && (
              <>
                <div className="flex items-center justify-between mb-6">
                  <div>
                    <h2 className="font-subheading-h2 text-subheading-h2 text-white font-semibold">API Keys</h2>
                    <p className="font-body-sm text-body-sm text-slate-400 mt-1">Manage API keys used by external systems to authenticate.</p>
                  </div>
                  <button className="btn-primary flex items-center gap-2">
                    <span className="material-symbols-outlined text-sm">add</span>
                    Generate Key
                  </button>
                </div>
                
                <div className="bg-slate-900/50 rounded-md border border-white/5 flex flex-col items-center justify-center py-12 px-4 text-center">
                  <div className="w-12 h-12 rounded-full glass-panel flex items-center justify-center mb-4 border border-white/10">
                    <span className="material-symbols-outlined text-slate-400 text-2xl">vpn_key_off</span>
                  </div>
                  <h3 className="text-white font-medium mb-1">No API Keys Generated</h3>
                  <p className="text-slate-400 text-sm max-w-sm">
                    You haven't generated any API keys yet. Create one to authenticate external agents and services.
                  </p>
                </div>
              </>
            )}

            {activeTab === "workspace" && (
              <>
                <div className="mb-6">
                  <h2 className="font-subheading-h2 text-subheading-h2 text-white font-semibold">Workspace Settings</h2>
                  <p className="font-body-sm text-body-sm text-slate-400 mt-1">Manage your team and workspace details.</p>
                </div>
                
                <div className="space-y-4">
                  <div>
                    <label className="block text-sm font-medium text-slate-300 mb-1">Workspace Name</label>
                    <input type="text" className="w-full glass-panel rounded-md px-3 py-2 text-white border border-white/10 focus:outline-none focus:border-primary/50" defaultValue="Acme Corp Production" />
                  </div>
                  
                  <div className="pt-4 border-t border-white/10 mt-6">
                    <h3 className="text-white font-medium mb-2">Team Members</h3>
                    <div className="bg-white/5 rounded-md p-4 flex items-center justify-between">
                      <div className="flex items-center gap-3">
                        <div className="w-8 h-8 rounded-full bg-primary/20 flex items-center justify-center text-primary font-bold">A</div>
                        <div>
                          <p className="text-white text-sm font-medium">Admin User</p>
                          <p className="text-slate-400 text-xs">admin@acme.com</p>
                        </div>
                      </div>
                      <span className="text-xs bg-primary/20 text-primary px-2 py-1 rounded">Owner</span>
                    </div>
                  </div>
                </div>
              </>
            )}

            {activeTab === "appearance" && (
              <>
                <div className="mb-6">
                  <h2 className="font-subheading-h2 text-subheading-h2 text-white font-semibold">Appearance</h2>
                  <p className="font-body-sm text-body-sm text-slate-400 mt-1">Customize how Agent Genome looks on your device.</p>
                </div>
                
                <div className="space-y-6">
                  <div>
                    <h3 className="text-white text-sm font-medium mb-3">Theme</h3>
                    <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
                      <button 
                        onClick={() => handleThemeChange('dark')}
                        className={`border-2 rounded-md p-4 flex flex-col items-center gap-2 transition-colors ${
                          theme === 'dark'
                            ? 'border-primary bg-slate-900/50'
                            : 'border-transparent hover:border-white/20 bg-slate-900/20'
                        }`}
                      >
                        <div className="w-12 h-12 rounded-full bg-slate-800 border border-slate-700 flex items-center justify-center">
                          <span className="material-symbols-outlined text-white">dark_mode</span>
                        </div>
                        <span className="text-white text-sm">Dark</span>
                      </button>
                      
                      <button 
                        onClick={() => handleThemeChange('light')}
                        className={`border-2 rounded-md p-4 flex flex-col items-center gap-2 transition-colors ${
                          theme === 'light'
                            ? 'border-primary bg-white/20'
                            : 'border-transparent hover:border-white/20 bg-white/5'
                        }`}
                      >
                        <div className="w-12 h-12 rounded-full glass-panel flex items-center justify-center">
                          <span className="material-symbols-outlined text-slate-800">light_mode</span>
                        </div>
                        <span className="text-white text-sm">Light (Liquid Glass)</span>
                      </button>
                    </div>
                  </div>
                </div>
              </>
            )}

          </div>
        </div>
      </div>
    </div>
  );
}
