import { useState, useRef, useEffect } from "react";
import { useAuth } from "../lib/auth";
import { NavLink } from "react-router-dom";
import Modal from "./Modal";

export default function TopNav() {
  const { logout, user } = useAuth();
  const [showNotifications, setShowNotifications] = useState(false);
  const [showProfile, setShowProfile] = useState(false);
  const [showHelp, setShowHelp] = useState(false);
  
  const notifRef = useRef(null);
  const profileRef = useRef(null);

  // Close dropdowns when clicking outside
  useEffect(() => {
    function handleClickOutside(event) {
      if (notifRef.current && !notifRef.current.contains(event.target)) {
        setShowNotifications(false);
      }
      if (profileRef.current && !profileRef.current.contains(event.target)) {
        setShowProfile(false);
      }
    }
    document.addEventListener("mousedown", handleClickOutside);
    return () => document.removeEventListener("mousedown", handleClickOutside);
  }, []);

  return (
    <>
      <header className="glass-panel-heavy border border-white/10 rounded-3xl flex justify-between items-center h-16 px-gap-section w-full sticky top-4 md:top-6 mb-4 md:mb-6 z-50">
        <div className="flex items-center gap-4 flex-1 max-w-md">
          <span className="md:hidden font-headline-h1-mobile text-headline-h1-mobile text-primary font-bold drop-shadow-[0_0_8px_rgba(76,215,246,0.5)]">
            Agent Genome
          </span>
          <div className="hidden md:flex relative group w-full">
            <span className="material-symbols-outlined absolute left-3 top-1/2 -translate-y-1/2 text-slate-400 group-focus-within:text-primary transition-colors text-[20px]">
              search
            </span>
            <input
              className="w-full glass-panel rounded-md py-2 pl-10 pr-4 text-white font-body-md text-body-md placeholder:text-slate-400 focus:outline-none focus:border-primary/50 focus:ring-1 focus:ring-primary/50 transition-all bg-white/5"
              placeholder="Search agents, policies, events..."
              type="text"
            />
          </div>
        </div>
        <div className="flex items-center gap-4">
          
          {/* Notifications Dropdown */}
          <div className="relative" ref={notifRef}>
            <button 
              onClick={() => setShowNotifications(!showNotifications)}
              className="text-slate-300 hover:text-white transition-colors active:opacity-80 p-1 relative"
            >
              <span className="material-symbols-outlined">notifications</span>
              <span className="absolute top-1 right-1 w-2 h-2 rounded-full bg-primary animate-pulse shadow-[0_0_5px_rgba(76,215,246,0.8)]"></span>
            </button>
            
            {showNotifications && (
              <div className="absolute right-0 mt-2 w-80 glass-panel-heavy border border-white/10 rounded-lg shadow-xl overflow-hidden z-50 animate-fade-in">
                <div className="p-3 border-b border-white/10 bg-white/5">
                  <h3 className="font-semibold text-white">Notifications</h3>
                </div>
                <div className="max-h-64 overflow-y-auto">
                  <div className="p-3 border-b border-white/5 hover:bg-white/5 transition-colors cursor-pointer">
                    <div className="flex items-start gap-3">
                      <span className="material-symbols-outlined text-amber-400 text-[20px]">warning</span>
                      <div>
                        <p className="text-sm text-white">Policy Violation Blocked</p>
                        <p className="text-xs text-slate-400 mt-1">Data exfiltration attempt by Data Scraper 9000 was blocked.</p>
                      </div>
                    </div>
                  </div>
                  <div className="p-3 hover:bg-white/5 transition-colors cursor-pointer">
                    <div className="flex items-start gap-3">
                      <span className="material-symbols-outlined text-primary text-[20px]">info</span>
                      <div>
                        <p className="text-sm text-white">Agent Deployed</p>
                        <p className="text-xs text-slate-400 mt-1">Customer Support Bot successfully updated to v2.1.</p>
                      </div>
                    </div>
                  </div>
                </div>
                <div className="p-2 border-t border-white/10 bg-white/5 text-center">
                  <NavLink to="/alerts" className="text-xs text-primary hover:underline">View all alerts</NavLink>
                </div>
              </div>
            )}
          </div>

          {/* Help Button */}
          <button 
            onClick={() => setShowHelp(true)}
            className="text-slate-300 hover:text-white transition-colors active:opacity-80 p-1"
          >
            <span className="material-symbols-outlined">help_outline</span>
          </button>

          {/* Profile Dropdown */}
          <div className="relative" ref={profileRef}>
            <button 
              onClick={() => setShowProfile(!showProfile)}
              className="text-slate-300 hover:text-white transition-colors active:opacity-80 p-1 rounded-full overflow-hidden border border-white/20 hover:border-primary/50 shadow-[0_0_10px_rgba(255,255,255,0.1)] flex items-center justify-center gap-2"
              title={`Profile ${user?.full_name || ''}`}
            >
              <span className="material-symbols-outlined">account_circle</span>
            </button>

            {showProfile && (
              <div className="absolute right-0 mt-2 w-48 glass-panel-heavy border border-white/10 rounded-lg shadow-xl overflow-hidden z-50 animate-fade-in">
                <div className="p-3 border-b border-white/10 bg-white/5">
                  <p className="text-sm font-medium text-white truncate">{user?.full_name || 'Admin User'}</p>
                  <p className="text-xs text-slate-400 truncate">{user?.email || 'admin@acme.com'}</p>
                </div>
                <div className="py-1">
                  <NavLink to="/settings" onClick={() => setShowProfile(false)} className="flex items-center gap-2 px-4 py-2 text-sm text-slate-300 hover:text-white hover:bg-white/10 w-full text-left transition-colors">
                    <span className="material-symbols-outlined text-[18px]">manage_accounts</span>
                    Account Settings
                  </NavLink>
                  <button onClick={logout} className="flex items-center gap-2 px-4 py-2 text-sm text-red-400 hover:text-red-300 hover:bg-white/10 w-full text-left transition-colors">
                    <span className="material-symbols-outlined text-[18px]">logout</span>
                    Logout
                  </button>
                </div>
              </div>
            )}
          </div>
        </div>
      </header>

      {/* Help Modal */}
      <Modal isOpen={showHelp} onClose={() => setShowHelp(false)} title="Agent Genome Help">
        <div className="space-y-4">
          <p className="text-sm text-slate-300">
            Welcome to Agent Genome! This platform provides enterprise observability, security, and cost analytics for your fleet of AI agents.
          </p>
          <div className="glass-panel p-4 rounded-md border border-white/10">
            <h4 className="font-semibold text-white mb-2">Quick Links</h4>
            <ul className="space-y-2 text-sm">
              <li>
                <a href="#" className="text-primary hover:underline flex items-center gap-2">
                  <span className="material-symbols-outlined text-[16px]">menu_book</span> Documentation
                </a>
              </li>
              <li>
                <a href="#" className="text-primary hover:underline flex items-center gap-2">
                  <span className="material-symbols-outlined text-[16px]">support_agent</span> Contact Support
                </a>
              </li>
              <li>
                <a href="#" className="text-primary hover:underline flex items-center gap-2">
                  <span className="material-symbols-outlined text-[16px]">bug_report</span> Report an Issue
                </a>
              </li>
            </ul>
          </div>
          <p className="text-xs text-slate-500 pt-4">
            Version 1.0.0 (Enterprise Edition)
          </p>
        </div>
      </Modal>
    </>
  );
}
