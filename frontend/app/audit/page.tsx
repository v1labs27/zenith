"use client";

import React, { useEffect, useState } from "react";
import { useAuth } from "@clerk/nextjs";
import { AppShell } from "@/components/AppShell";
import { apiFetch } from "@/lib/api";

interface AuditEventView {
  event_id: string;
  request_id: string;
  event_type: string;
  timestamp: string;
  role?: string | null;
  database_engine: string;
  authorization_decision?: string | null;
  error_code?: string | null;
}

export default function AuditPage() {
  const { getToken } = useAuth();
  const [events, setEvents] = useState<AuditEventView[]>([]);

  useEffect(() => {
    (async () => {
      try {
        const tok = await getToken();
        const res = await apiFetch<{ events: AuditEventView[] }>("/api/v1/audit?limit=50", tok);
        setEvents(res.events);
      } catch {}
    })();
  }, [getToken]);

  return (
    <AppShell title="Audit Trail" subtitle="Scoped persistent audit events (zero raw PII)">
      <div style={{ background: "#fffefa", border: "2px solid #191919", boxShadow: "3px 3px 0 #191919", padding: "0.9rem", overflowX: "auto" }}>
        <table style={{ width: "100%", borderCollapse: "collapse", fontSize: "0.82rem" }}>
          <thead>
            <tr style={{ borderBottom: "2px solid #191919", textAlign: "left" }}>
              <th style={{ padding: "0.4rem" }}>Timestamp</th>
              <th style={{ padding: "0.4rem" }}>Event</th>
              <th style={{ padding: "0.4rem" }}>Role</th>
              <th style={{ padding: "0.4rem" }}>Engine</th>
              <th style={{ padding: "0.4rem" }}>Decision / Error</th>
            </tr>
          </thead>
          <tbody>
            {events.map((e) => (
              <tr key={e.event_id} style={{ borderBottom: "1px solid #ddd" }}>
                <td style={{ padding: "0.4rem", fontFamily: "monospace" }}>{e.timestamp.slice(0, 19)}</td>
                <td style={{ padding: "0.4rem", fontWeight: 700 }}>{e.event_type}</td>
                <td style={{ padding: "0.4rem" }}>{e.role || "—"}</td>
                <td style={{ padding: "0.4rem" }}>{e.database_engine}</td>
                <td style={{ padding: "0.4rem" }}>{e.error_code || e.authorization_decision || "—"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </AppShell>
  );
}
