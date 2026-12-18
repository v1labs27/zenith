"use client";

import React, { useEffect, useState } from "react";
import { useAuth } from "@clerk/nextjs";
import { AppShell } from "@/components/AppShell";
import { apiFetch } from "@/lib/api";

export default function AnalyticsPage() {
  const { getToken } = useAuth();
  const [data, setData] = useState<Record<string, unknown> | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    (async () => {
      try {
        const tok = await getToken();
        const res = await apiFetch<Record<string, unknown>>("/api/v1/analytics", tok);
        setData(res);
      } catch (e: unknown) {
        setError(e instanceof Error ? e.message : "Analytics unavailable");
      }
    })();
  }, [getToken]);

  return (
    <AppShell title="Analytics" subtitle="Audit-derived privacy & query statistics (Admin / Auditor)">
      {error && (
        <div style={{ background: "#ffd426", border: "2px solid #191919", boxShadow: "3px 3px 0 #191919", padding: "1rem", fontWeight: 700 }}>
          {error}
        </div>
      )}
      {data && (
        <div style={{ background: "#fffefa", border: "2px solid #191919", boxShadow: "3px 3px 0 #191919", padding: "1rem" }}>
          <pre style={{ margin: 0, fontSize: "0.84rem" }}>{JSON.stringify(data, null, 2)}</pre>
        </div>
      )}
    </AppShell>
  );
}
