"use client";

import React, { useEffect, useState } from "react";
import { useAuth } from "@clerk/nextjs";
import { AppShell } from "@/components/AppShell";
import { apiFetch, DatabaseInfo } from "@/lib/api";

export default function DashboardPage() {
  const { getToken } = useAuth();
  const [dbs, setDbs] = useState<DatabaseInfo[]>([]);
  const [catalogTotal, setCatalogTotal] = useState<number | null>(null);
  const [auditCount, setAuditCount] = useState<number | null>(null);
  const [analytics, setAnalytics] = useState<Record<string, unknown> | null>(null);
  const [analyticsDenied, setAnalyticsDenied] = useState(false);

  useEffect(() => {
    (async () => {
      const tok = await getToken();
      if (!tok) return;
      try {
        const dbRes = await apiFetch<{ databases: DatabaseInfo[] }>("/api/v1/databases", tok);
        setDbs(dbRes.databases);
      } catch {}
      try {
        const catRes = await apiFetch<{ total: number }>("/api/v1/catalog?limit=1", tok);
        setCatalogTotal(catRes.total);
      } catch {}
      try {
        const audRes = await apiFetch<{ events: unknown[] }>("/api/v1/audit?limit=10", tok);
        setAuditCount(audRes.events.length);
      } catch {}
      try {
        const anaRes = await apiFetch<Record<string, unknown>>("/api/v1/analytics", tok);
        setAnalytics(anaRes);
      } catch {
        setAnalyticsDenied(true);
      }
    })();
  }, [getToken]);

  const cardStyle = (bg: string): React.CSSProperties => ({
    background: bg,
    border: "2px solid #191919",
    boxShadow: "3px 3px 0 #191919",
    padding: "0.9rem 1rem",
    borderRadius: "3px",
  });

  return (
    <AppShell title="PRIVORA Dashboard" subtitle="Deterministic-first PII protection & masked query overview">
      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(190px, 1fr))", gap: "1rem", marginBottom: "1.25rem" }}>
        <div style={cardStyle("#ffd426")}>
          <div style={{ fontSize: "0.75rem", fontWeight: 700 }}>AUTHORIZED DATABASES</div>
          <div style={{ fontSize: "1.8rem", fontWeight: 800, marginTop: "0.25rem" }}>{dbs.length || "—"}</div>
        </div>
        <div style={cardStyle("#79dca6")}>
          <div style={{ fontSize: "0.75rem", fontWeight: 700 }}>CATALOGED COLUMNS</div>
          <div style={{ fontSize: "1.8rem", fontWeight: 800, marginTop: "0.25rem" }}>{catalogTotal ?? "—"}</div>
        </div>
        <div style={cardStyle("#b58af3")}>
          <div style={{ fontSize: "0.75rem", fontWeight: 700 }}>RECENT AUDIT EVENTS</div>
          <div style={{ fontSize: "1.8rem", fontWeight: 800, marginTop: "0.25rem" }}>{auditCount ?? "—"}</div>
        </div>
        <div style={cardStyle("#fffefa")}>
          <div style={{ fontSize: "0.75rem", fontWeight: 700 }}>UNIQUE REQUESTS</div>
          <div style={{ fontSize: "1.8rem", fontWeight: 800, marginTop: "0.25rem" }}>
            {analytics ? String(analytics.unique_requests ?? "—") : analyticsDenied ? "Restricted" : "—"}
          </div>
        </div>
      </div>

      <div style={{ display: "grid", gridTemplateColumns: "2fr 1fr", gap: "1rem" }}>
        <div style={cardStyle("#fffefa")}>
          <h2 style={{ margin: "0 0 0.6rem", fontSize: "1rem", fontWeight: 800 }}>Authorized Databases</h2>
          <table style={{ width: "100%", borderCollapse: "collapse", fontSize: "0.85rem" }}>
            <thead>
              <tr style={{ borderBottom: "2px solid #191919", textAlign: "left" }}>
                <th style={{ padding: "0.4rem" }}>Database ID</th>
                <th style={{ padding: "0.4rem" }}>Engine</th>
                <th style={{ padding: "0.4rem" }}>Mode</th>
              </tr>
            </thead>
            <tbody>
              {dbs.map((d) => (
                <tr key={d.database_id} style={{ borderBottom: "1px solid #ddd" }}>
                  <td style={{ padding: "0.45rem", fontFamily: "monospace" }}>{d.database_id}</td>
                  <td style={{ padding: "0.45rem" }}>{d.engine}</td>
                  <td style={{ padding: "0.45rem" }}>Read-Only</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <div style={cardStyle("#fffefa")}>
          <h2 style={{ margin: "0 0 0.6rem", fontSize: "1rem", fontWeight: 800 }}>Security Posture</h2>
          <ul style={{ margin: 0, paddingLeft: "1.1rem", fontSize: "0.84rem", lineHeight: 1.6 }}>
            <li>Clerk RS256 Session Auth: Active</li>
            <li>SQLGlot AST Validation: Active</li>
            <li>Dynamic Masking: Active</li>
            <li>Fail-Closed Audit: Active</li>
            <li>AI Features: Disabled (Phase 00–11)</li>
          </ul>
        </div>
      </div>
    </AppShell>
  );
}
