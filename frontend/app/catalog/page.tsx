"use client";

import React, { useEffect, useState } from "react";
import { useAuth } from "@clerk/nextjs";
import { AppShell } from "@/components/AppShell";
import { apiFetch } from "@/lib/api";

interface CatalogItem {
  qualified_name: string;
  table_name: string;
  column_name: string;
  primary_info_type: string;
  primary_sensitivity: string;
  evidence_strength: string;
  review_required: boolean;
}

export default function CatalogPage() {
  const { getToken } = useAuth();
  const [items, setItems] = useState<CatalogItem[]>([]);
  const [total, setTotal] = useState(0);
  const [filter, setFilter] = useState("");

  useEffect(() => {
    (async () => {
      try {
        const tok = await getToken();
        const res = await apiFetch<{ total: number; items: CatalogItem[] }>("/api/v1/catalog?limit=150", tok);
        setTotal(res.total);
        setItems(res.items);
      } catch {}
    })();
  }, [getToken]);

  const filtered = items.filter((i) => !filter || i.primary_sensitivity === filter);

  return (
    <AppShell title="Sensitivity Catalog" subtitle={`Total cataloged columns: ${total}`}>
      <div style={{ marginBottom: "1rem" }}>
        <select value={filter} onChange={(e) => setFilter(e.target.value)} style={{ padding: "0.45rem", border: "2px solid #191919", background: "#fffefa" }}>
          <option value="">All Sensitivity Tags</option>
          <option value="PII_HIGH">PII_HIGH</option>
          <option value="FINANCIAL_CONFIDENTIAL">FINANCIAL_CONFIDENTIAL</option>
          <option value="UNKNOWN">UNKNOWN</option>
        </select>
      </div>
      <div style={{ background: "#fffefa", border: "2px solid #191919", boxShadow: "3px 3px 0 #191919", padding: "0.9rem", overflowX: "auto" }}>
        <table style={{ width: "100%", borderCollapse: "collapse", fontSize: "0.82rem" }}>
          <thead>
            <tr style={{ borderBottom: "2px solid #191919", textAlign: "left" }}>
              <th style={{ padding: "0.4rem" }}>Table.Column</th>
              <th style={{ padding: "0.4rem" }}>Info Type</th>
              <th style={{ padding: "0.4rem" }}>Sensitivity</th>
              <th style={{ padding: "0.4rem" }}>Strength</th>
              <th style={{ padding: "0.4rem" }}>Review</th>
            </tr>
          </thead>
          <tbody>
            {filtered.map((c) => (
              <tr key={c.qualified_name} style={{ borderBottom: "1px solid #ddd" }}>
                <td style={{ padding: "0.4rem", fontFamily: "monospace" }}>{c.table_name}.{c.column_name}</td>
                <td style={{ padding: "0.4rem" }}>{c.primary_info_type}</td>
                <td style={{ padding: "0.4rem", fontWeight: 700 }}>{c.primary_sensitivity}</td>
                <td style={{ padding: "0.4rem" }}>{c.evidence_strength}</td>
                <td style={{ padding: "0.4rem" }}>{c.review_required ? "Required" : "OK"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </AppShell>
  );
}
