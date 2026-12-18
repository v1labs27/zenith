"use client";

import React, { useEffect, useState } from "react";
import { useAuth } from "@clerk/nextjs";
import { AppShell } from "@/components/AppShell";
import { apiFetch } from "@/lib/api";

interface SchemaTable {
  name: string;
  row_count: number;
  columns: { name: string; data_type: string; nullable: boolean; is_primary_key: boolean }[];
}

export default function SchemaPage() {
  const { getToken } = useAuth();
  const [databaseId, setDatabaseId] = useState("sqlite_saffron");
  const [tables, setTables] = useState<SchemaTable[]>([]);
  const [search, setSearch] = useState("");
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    (async () => {
      setError(null);
      try {
        const tok = await getToken();
        const res = await apiFetch<{ tables: SchemaTable[] }>(`/api/v1/schema?database_id=${databaseId}`, tok);
        setTables(res.tables);
      } catch (e: unknown) {
        setError(e instanceof Error ? e.message : "Failed to load schema");
      }
    })();
  }, [databaseId, getToken]);

  const filtered = tables.filter((t) => t.name.toLowerCase().includes(search.toLowerCase()));

  return (
    <AppShell title="Schema Explorer" subtitle="Discovered tables, columns, and record counts (no raw sample rows)">
      <div style={{ display: "flex", gap: "0.75rem", marginBottom: "1rem" }}>
        <select value={databaseId} onChange={(e) => setDatabaseId(e.target.value)} style={{ padding: "0.45rem", border: "2px solid #191919", background: "#fffefa" }}>
          <option value="sqlite_saffron">sqlite_saffron</option>
          <option value="postgres_privora">postgres_privora</option>
        </select>
        <input
          placeholder="Filter tables..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          style={{ padding: "0.45rem 0.65rem", border: "2px solid #191919", background: "#fffefa", flex: 1 }}
        />
      </div>
      {error && <div style={{ color: "#ff4549", fontWeight: 700, marginBottom: "1rem" }}>{error}</div>}
      <div style={{ display: "flex", flexDirection: "column", gap: "1rem" }}>
        {filtered.map((t) => (
          <div key={t.name} style={{ background: "#fffefa", border: "2px solid #191919", boxShadow: "3px 3px 0 #191919", padding: "0.9rem" }}>
            <div style={{ display: "flex", justifyContent: "space-between", fontWeight: 800, marginBottom: "0.5rem" }}>
              <span style={{ fontFamily: "monospace" }}>{t.name}</span>
              <span>{t.row_count.toLocaleString()} rows • {t.columns.length} cols</span>
            </div>
            <div style={{ display: "flex", flexWrap: "wrap", gap: "0.4rem" }}>
              {t.columns.map((c) => (
                <span key={c.name} style={{ fontSize: "0.76rem", fontFamily: "monospace", padding: "0.2rem 0.45rem", border: "1px solid #191919", background: c.is_primary_key ? "#ffd426" : "#f8f7f0" }}>
                  {c.name} ({c.data_type})
                </span>
              ))}
            </div>
          </div>
        ))}
      </div>
    </AppShell>
  );
}
