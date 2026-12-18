"use client";

import React, { useEffect, useState } from "react";
import { useAuth } from "@clerk/nextjs";
import { AppShell } from "@/components/AppShell";
import { apiFetch, DatabaseInfo } from "@/lib/api";

export default function DatabasesPage() {
  const { getToken } = useAuth();
  const [dbs, setDbs] = useState<DatabaseInfo[]>([]);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    (async () => {
      try {
        const tok = await getToken();
        const res = await apiFetch<{ databases: DatabaseInfo[] }>("/api/v1/databases", tok);
        setDbs(res.databases);
      } catch (e: unknown) {
        setError(e instanceof Error ? e.message : "Failed to load databases");
      }
    })();
  }, [getToken]);

  return (
    <AppShell title="Databases" subtitle="Approved read-only banking database connections">
      {error && <div style={{ color: "#ff4549", fontWeight: 700 }}>{error}</div>}
      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(260px, 1fr))", gap: "1rem" }}>
        {dbs.map((d) => (
          <div key={d.database_id} style={{ background: "#fffefa", border: "2px solid #191919", boxShadow: "3px 3px 0 #191919", padding: "1rem" }}>
            <div style={{ fontWeight: 800, fontSize: "1.05rem", fontFamily: "monospace" }}>{d.database_id}</div>
            <div style={{ marginTop: "0.35rem", fontSize: "0.85rem" }}>Engine: <strong>{d.engine}</strong></div>
            <div style={{ marginTop: "0.25rem", fontSize: "0.8rem", color: "#555" }}>Access: Read-Only Enforced</div>
          </div>
        ))}
      </div>
    </AppShell>
  );
}
