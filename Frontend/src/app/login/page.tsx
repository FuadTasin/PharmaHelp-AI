"use client";

import { FormEvent, useState } from "react";
import { useRouter } from "next/navigation";
import { Pill } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { saveAuth } from "@/lib/auth";

interface LoginResponse {
  access_token: string;
  token_type: string;
}

interface MeResponse {
  id: string;
  email: string;
  role: string;
}

export default function LoginPage() {
  const router = useRouter();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setError(null);
    setLoading(true);

    try {
      const data = await apiFetch<LoginResponse>("/auth/login", {
        method: "POST",
        body: JSON.stringify({ email, password }),
      });
      saveAuth(data.access_token, email);

      // Sync exact user profile & role from /v1/auth/me
      try {
        const me = await apiFetch<MeResponse>("/auth/me");
        localStorage.setItem("pharmahelp_user", JSON.stringify(me));
      } catch {
        // fallback to decoded JWT already saved above
      }

      router.replace("/inventory");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Login failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="flex min-h-screen items-center justify-center bg-slate-50 p-4">
      <div className="w-full max-w-md rounded-2xl border border-slate-200 bg-white p-8 shadow-sm">
        <div className="mb-6 flex items-center gap-2 text-emerald-700">
          <Pill className="h-6 w-6" />
          <h1 className="text-2xl font-bold">PharmaHelp</h1>
        </div>
        <p className="mb-6 text-sm text-slate-600">
          Sign in to access inventory analytics, procurement, and the AI Copilot.
        </p>

        {error && (
          <div className="mb-4 rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="mb-1 block text-xs font-medium text-slate-700">
              Email
            </label>
            <input
              type="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="admin@pharmastock.ai"
              className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:border-emerald-500 focus:outline-none"
            />
          </div>

          <div>
            <label className="mb-1 block text-xs font-medium text-slate-700">
              Password
            </label>
            <input
              type="password"
              required
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="••••••••"
              className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:border-emerald-500 focus:outline-none"
            />
          </div>

          <button
            type="submit"
            disabled={loading}
            className="w-full rounded-lg bg-emerald-600 py-2 text-sm font-semibold text-white transition hover:bg-emerald-700 disabled:opacity-50"
          >
            {loading ? "Signing in..." : "Sign In"}
          </button>
        </form>

        <div className="mt-6 border-t border-slate-100 pt-4">
          <p className="mb-2 text-xs font-medium text-slate-500">
            Quick-fill seeded accounts:
          </p>
          <div className="flex gap-2">
            <button
              type="button"
              onClick={() => {
                setEmail("admin@pharmastock.ai");
                setPassword("AdminPassword123!");
              }}
              className="flex-1 rounded-lg border border-slate-200 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50"
            >
              Admin
            </button>
            <button
              type="button"
              onClick={() => {
                setEmail("staff@pharmastock.ai");
                setPassword("StaffPassword123!");
              }}
              className="flex-1 rounded-lg border border-slate-200 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50"
            >
              Staff
            </button>
          </div>
        </div>
      </div>
    </main>
  );
}