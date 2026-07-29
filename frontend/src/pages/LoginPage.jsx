import { useState, useEffect } from "react";
import { useAuth } from "../lib/auth";
import { useNavigate } from "react-router-dom";

export default function LoginPage() {
  const { login, isAuthenticated } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState("admin@acme.com");
  const [password, setPassword] = useState("admin123");
  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(false);

  // If already logged in, redirect immediately
  useEffect(() => {
    if (isAuthenticated) {
      navigate("/");
    }
  }, [isAuthenticated, navigate]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setIsLoading(true);

    const result = await login(email, password);
    
    if (!result.success) {
      setError(result.error || "Login failed");
      setIsLoading(false);
    } else {
      navigate("/");
    }
  };

  return (
    <div className="flex min-h-screen items-center justify-center relative overflow-hidden bg-slate-900 font-body-md text-slate-200">
      {/* Background Orbs */}
      <div className="absolute top-[10%] left-[20%] w-[40vw] h-[40vw] bg-primary/20 rounded-full blur-[120px] pointer-events-none z-0"></div>
      <div className="absolute bottom-[10%] right-[20%] w-[30vw] h-[30vw] bg-secondary-container/20 rounded-full blur-[100px] pointer-events-none z-0"></div>

      <div className="glass-panel-heavy p-8 rounded-2xl w-full max-w-md relative z-10 flex flex-col gap-6 shadow-2xl border border-white/20">
        <div className="text-center">
          <div className="w-16 h-16 mx-auto mb-4 rounded-xl glass-panel flex items-center justify-center border-primary/30 shadow-[0_0_20px_rgba(6,182,212,0.4)]">
            <span className="material-symbols-outlined text-[32px] text-primary" style={{ fontVariationSettings: "'FILL' 1" }}>
              hub
            </span>
          </div>
          <h1 className="font-headline-h1 text-headline-h1 font-bold text-white mb-2">
            Agent Genome
          </h1>
          <p className="text-slate-400 font-body-md">
            Enterprise Observability Login
          </p>
        </div>

        <form onSubmit={handleSubmit} className="flex flex-col gap-4">
          {error && (
            <div className="bg-error/20 border border-error/50 text-red-300 px-4 py-3 rounded-md text-sm">
              {error}
            </div>
          )}
          
          <div className="flex flex-col gap-2">
            <label className="font-label-sm text-slate-300 uppercase tracking-wider">Email</label>
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="glass-input w-full px-4 py-3 rounded-lg focus-ring"
              required
            />
          </div>

          <div className="flex flex-col gap-2">
            <label className="font-label-sm text-slate-300 uppercase tracking-wider">Password</label>
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="glass-input w-full px-4 py-3 rounded-lg focus-ring"
              required
            />
          </div>

          <button
            type="submit"
            disabled={isLoading}
            className="mt-4 bg-primary text-on-primary font-semibold py-3 rounded-lg hover:bg-primary/90 transition-colors shadow-[0_0_15px_rgba(76,215,246,0.4)] disabled:opacity-50"
          >
            {isLoading ? "Signing in..." : "Sign In"}
          </button>
        </form>
      </div>
    </div>
  );
}
