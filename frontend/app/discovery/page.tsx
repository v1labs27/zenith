"use client";

import React, { useState } from "react";
import { useAuth } from "@clerk/nextjs";
import { AppShell } from "@/components/AppShell";
import { apiFetch } from "@/lib/api";

export default function DiscoveryPage() {
  const { getToken } = useAuth();
  const [databaseId, setDatabaseId] = useState("sqlite_saffron");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<Record<string, unknown> | null>(null);
  const [error, setError] = useState<string | null>(null);

  async function runScan() {
    setLoading(true);
    setError(null);
    try {
      const tok = await getToken();
      const res = await apiFetch<Record<string, unknown>>(`/api/v1/scan?database_id=${databaseId}&sample_limit=25`, tok, {
        method: "POST",
      });
      setResult(res);
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : "Scan failed or forbidden");
    } finally {
      setLoading(false);
    }
  }

  return (
    <AppShell title="PII Discovery" subtitle="Run deterministic schema & sample-row sensitivity scan (Admin / Auditor)">
      <div style={{ background: "#fffefa", border: "2px solid #191919", boxShadow: "3px 3px 0 #191919", padding: "1rem", marginBottom: "1rem", display: "flex", gap: "0.75rem", alignItems: "center" }}>
        <select value={databaseId} onChange={(e) => setDatabaseId(e.target.value)} style={{ padding: "0.45rem", border: "2px solid #191919", background: "#fffefa" }}>
          <option value="sqlite_saffron">sqlite_saffron</option>
          <option value="postgres_privora">postgres_privora</option>
        </select>
        <button type="button" disabled={loading} onClick={runScan} style={{ padding: "0.5rem 1rem", background: "#575bf5", color: "#fffefa", border: "2px solid #191919", boxShadow: "3px 3px 0 #191919", fontWeight: 700, cursor: "pointer" }}>
          {loading ? "Scanning..." : "Start Sensitivity Scan"}
        </button>
      </div>
      {error && <div style={{ background: "#ff4549", color: "#fffefa", border: "2px solid #191919", padding: "0.75rem", fontWeight: 700 }}>{error}</div>}
      {result && (
        <div style={{ background: "#fffefa", border: "2px solid #191919", boxShadow: "3px 3px 0 #191919", padding: "1rem" }}>
          <pre style={{ margin: 0, fontSize: "0.82rem" }}>{JSON.stringify(result, null, 2)}</pre>
        </div>
      )}
    </AppShell>
  );
}
