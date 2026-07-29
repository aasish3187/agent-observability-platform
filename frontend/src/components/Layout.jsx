import { useEffect } from "react";
import { Outlet } from "react-router-dom";
import Sidebar from "./Sidebar";
import TopNav from "./TopNav";
import { useAuth } from "../lib/auth";
import { getWebSocket } from "../lib/ws";

export default function Layout() {
  const { user } = useAuth();

  useEffect(() => {
    if (user?.workspace_id) {
      // Initialize WebSocket connection when the layout mounts
      // This ensures we listen for alerts across the whole app
      const ws = getWebSocket(user.workspace_id);

      const handleAlert = (alert) => {
        // Here you would typically dispatch to a global toast system
        console.log("New Alert Received:", alert);
      };

      const cleanup = ws.subscribe("alert", handleAlert);
      return cleanup;
    }
  }, [user?.workspace_id]);

  return (
    <div className="flex h-screen relative overflow-hidden p-4 md:p-6 gap-4 md:gap-6 text-slate-200 font-body-md text-body-md antialiased selection:bg-primary selection:text-on-primary bg-transparent">
      {/* Background Ambient Orbs for Glass Effect */}
      <div className="absolute top-[-10%] left-[-10%] w-[40vw] h-[40vw] bg-primary/20 rounded-full blur-[120px] pointer-events-none z-0"></div>
      <div className="absolute bottom-[-20%] right-[-10%] w-[50vw] h-[50vw] bg-secondary-container/20 rounded-full blur-[150px] pointer-events-none z-0"></div>
      <div className="absolute top-[40%] left-[60%] w-[30vw] h-[30vw] bg-success/10 rounded-full blur-[100px] pointer-events-none z-0"></div>

      <Sidebar />
      
      <div className="flex-1 flex flex-col min-w-0 bg-transparent relative z-10">
        <TopNav />
        <main className="flex-1 overflow-y-auto p-gap-section scroll-smooth">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
