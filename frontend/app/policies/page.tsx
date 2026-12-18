"use client";

import React, { useEffect, useState } from "react";
import { useAuth } from "@clerk/nextjs";
import { AppShell } from "@/components/AppShell";
import { apiFetch } from "@/lib/api";

interface PolicyRuleView {
  rule_id: string;
  role: string;
  action: string;
  sensitivity_tag?: string | null;
  info_type?: string | null;
  priority: number;
}

export default function PoliciesPage() {
  const { getToken } = useAuth();
  const [data, setData] = useState<{ policy_version: string; role: string; rules: PolicyRuleView[] } | null>(null);

  useEffect(() => {
    (async () => {
      try {
        const tok = await getToken();
        const res = await apiFetch<{ policy_version: string; role: string; rules: PolicyRuleView[] }>("/api/v1/policies", tok);
        setData(res);
      } catch {}
    })();
  }, [getToken]);

  return (
    <AppShell title="Privacy Policies" subtitle={data ? `Role: ${data.role} • Policy v${data.policy_version} (Read-Only)` : "Loading..."}>
      <div style={{ background: "#fffefa", border: "2px solid #191919", boxShadow: "3px 3px 0 #191919", padding: "0.9rem", overflowX: "auto" }}>
        <table style={{ width: "100%", borderCollapse: "collapse", fontSize: "0.84rem" }}>
          <thead>
            <tr style={{ borderBottom: "2px solid #191919", textAlign: "left" }}>
              <th style={{ padding: "0.4rem" }}>Rule ID</th>
              <th style={{ padding: "0.4rem" }}>Target</th>
              <th style={{ padding: "0.4rem" }}>Action</th>
              <th style={{ padding: "0.4rem" }}>Priority</th>
            </tr>
          </thead>
          <tbody>
            {data?.rules.map((r) => (
              <tr key={r.rule_id} style={{ borderBottom: "1px solid #ddd" }}>
                <td style={{ padding: "0.4rem", fontFamily: "monospace" }}>{r.rule_id}</td>
                <td style={{ padding: "0.4rem" }}>{r.info_type || r.sensitivity_tag || "—"}</td>
                <td style={{ padding: "0.4rem", fontWeight: 700 }}>{r.action}</td>
                <td style={{ padding: "0.4rem" }}>{r.priority}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </AppShell>
  );
}
