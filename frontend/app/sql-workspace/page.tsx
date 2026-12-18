"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { useAuth } from "@clerk/nextjs";
import { AppShell } from "@/components/AppShell";
import { apiFetch, AuthMeResponse, ProtectedQueryResponse } from "@/lib/api";

interface SchemaTable {
  name: string;
  row_count: number;
  columns: { name: string; data_type: string }[];
}

const EXAMPLE_QUERIES = [
  { label: "KYC (PAN & Aadhaar)", sql: "SELECT pan_no, aadhaar_no FROM kyc_records LIMIT 5" },
  { label: "Customers (Name & Phone)", sql: "SELECT cust_nm, mob_no, emailid FROM customers LIMIT 5" },
  { label: "Accounts (Account & Balance)", sql: "SELECT account_no, curr_bal FROM accounts LIMIT 5" },
  { label: "Cards (Card & Name)", sql: "SELECT CARD_NO, NAME_ON_CARD FROM cards LIMIT 5" },
  { label: "Transactions (Amount & Narration)", sql: "SELECT txn_id, amount_inr, narration FROM transactions LIMIT 5" },
  { label: "Denied Write Test (DROP)", sql: "DROP TABLE customers" },
];

export default function SqlWorkspacePage() {
  const { getToken } = useAuth();
  const [me, setMe] = useState<AuthMeResponse | null>(null);
  const [databaseId, setDatabaseId] = useState("sqlite_saffron");
  const [tables, setTables] = useState<SchemaTable[]>([]);
  const [sql, setSql] = useState(EXAMPLE_QUERIES[0].sql);
  const [validation, setValidation] = useState<Record<string, unknown> | null>(null);
  const [result, setResult] = useState<ProtectedQueryResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    (async () => {
      try {
        const tok = await getToken();
        if (!tok) return;
        const m = await apiFetch<AuthMeResponse>("/api/v1/auth/me", tok);
        setMe(m);
      } catch {}
    })();
  }, [getToken]);

  useEffect(() => {
    (async () => {
      try {
        const tok = await getToken();
        if (!tok) return;
        const res = await apiFetch<{ tables: SchemaTable[] }>(`/api/v1/schema?database_id=${databaseId}`, tok);
        setTables(res.tables);
      } catch {}
    })();
  }, [databaseId, getToken]);

  async function handleValidate() {
    setLoading(true);
    setError(null);
    try {
      const tok = await getToken();
      const res = await apiFetch<Record<string, unknown>>("/api/v1/query/validate", tok, {
        method: "POST",
        body: JSON.stringify({ database_id: databaseId, sql }),
      });
      setValidation(res);
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : "Validation failed");
    } finally {
      setLoading(false);
    }
  }

  async function handleExecute() {
    setLoading(true);
    setError(null);
    try {
      const tok = await getToken();
      const res = await apiFetch<ProtectedQueryResponse>("/api/v1/query/execute", tok, {
        method: "POST",
        body: JSON.stringify({ database_id: databaseId, sql }),
      });
      setResult(res);
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : "Execution failed");
    } finally {
      setLoading(false);
    }
  }

  function handleClear() {
    setSql("");
    setValidation(null);
    setResult(null);
    setError(null);
  }

  return (
    <AppShell
      title="Protected Query Execution"
      subtitle="Authenticated, SQLGlot-validated, policy-enforced, dynamically masked SQL execution"
    >
      <div style={{ display: "flex", flexWrap: "wrap", gap: "0.75rem", marginBottom: "1rem" }}>
        <div style={{ background: "#79dca6", border: "2px solid #191919", boxShadow: "3px 3px 0 #191919", padding: "0.45rem 0.75rem", fontSize: "0.82rem", fontWeight: 700 }}>
          Identity: <code>{me?.user_id || "—"}</code>
        </div>
        <div style={{ background: "#ffd426", border: "2px solid #191919", boxShadow: "3px 3px 0 #191919", padding: "0.45rem 0.75rem", fontSize: "0.82rem", fontWeight: 700 }}>
          Authorized Role: {me?.role || "—"}
        </div>
        <div style={{ background: "#fffefa", border: "2px solid #191919", boxShadow: "3px 3px 0 #191919", padding: "0.45rem 0.75rem", fontSize: "0.82rem", fontWeight: 700 }}>
          Pipeline: Auth → SQLGlot AST → Policy → Catalog → Read-Only DB → Masking → Audit
        </div>
      </div>

      <div style={{ display: "grid", gridTemplateColumns: "260px 1fr", gap: "1rem", alignItems: "start" }}>
        <div style={{ background: "#fffefa", border: "2px solid #191919", boxShadow: "3px 3px 0 #191919", padding: "0.85rem", maxHeight: 540, overflowY: "auto" }}>
          <div style={{ fontWeight: 800, fontSize: "0.9rem", marginBottom: "0.5rem" }}>Schema Reference ({databaseId})</div>
          {tables.map((t) => (
            <div key={t.name} style={{ marginBottom: "0.6rem", paddingBottom: "0.4rem", borderBottom: "1px solid #ddd" }}>
              <button
                type="button"
                onClick={() => {
                  setSql(`SELECT * FROM ${t.name} LIMIT 5`);
                  setValidation(null);
                }}
                style={{ background: "none", border: 0, padding: 0, fontFamily: "monospace", fontWeight: 700, fontSize: "0.82rem", cursor: "pointer", textAlign: "left" }}
              >
                {t.name} ({t.row_count.toLocaleString()})
              </button>
              <div style={{ fontSize: "0.72rem", color: "#555", fontFamily: "monospace", marginTop: "0.15rem" }}>
                {t.columns.slice(0, 6).map((c) => c.name).join(", ")}
                {t.columns.length > 6 ? "…" : ""}
              </div>
            </div>
          ))}
        </div>

        <div>
          <div style={{ background: "#fffefa", border: "2px solid #191919", boxShadow: "3px 3px 0 #191919", padding: "1rem", marginBottom: "1rem" }}>
            <div style={{ display: "flex", flexWrap: "wrap", gap: "0.75rem", marginBottom: "0.75rem", alignItems: "center" }}>
              <label style={{ fontWeight: 700, fontSize: "0.85rem" }}>Database:</label>
              <select
                value={databaseId}
                onChange={(e) => {
                  setDatabaseId(e.target.value);
                  setValidation(null);
                  setResult(null);
                }}
                style={{ padding: "0.4rem", border: "2px solid #191919", background: "#fffefa", fontFamily: "monospace" }}
              >
                <option value="sqlite_saffron">sqlite_saffron (SQLite)</option>
                <option value="postgres_privora">postgres_privora (PostgreSQL)</option>
              </select>

              <label style={{ fontWeight: 700, fontSize: "0.85rem", marginLeft: "0.5rem" }}>Examples:</label>
              <select
                value=""
                onChange={(e) => {
                  if (e.target.value) {
                    setSql(e.target.value);
                    setValidation(null);
                  }
                }}
                style={{ padding: "0.4rem", border: "2px solid #191919", background: "#fffefa" }}
              >
                <option value="">Load example query…</option>
                {EXAMPLE_QUERIES.map((q) => (
                  <option key={q.label} value={q.sql}>{q.label}</option>
                ))}
              </select>
            </div>

            <textarea
              rows={4}
              value={sql}
              onChange={(e) => {
                setSql(e.target.value);
                setValidation(null);
              }}
              style={{ width: "100%", padding: "0.6rem", border: "2px solid #191919", fontFamily: "monospace", fontSize: "0.88rem", marginBottom: "0.75rem" }}
            />

            <div style={{ display: "flex", gap: "0.75rem", flexWrap: "wrap" }}>
              <button type="button" disabled={loading} onClick={handleValidate} style={{ padding: "0.5rem 1rem", background: "#ffd426", border: "2px solid #191919", boxShadow: "3px 3px 0 #191919", fontWeight: 700, cursor: "pointer" }}>
                Validate Query
              </button>
              <button type="button" disabled={loading} onClick={handleExecute} style={{ padding: "0.5rem 1rem", background: "#575bf5", color: "#fffefa", border: "2px solid #191919", boxShadow: "3px 3px 0 #191919", fontWeight: 700, cursor: "pointer" }}>
                Execute Protected Query
              </button>
              <button type="button" disabled={loading} onClick={handleClear} style={{ padding: "0.5rem 1rem", background: "#fffefa", border: "2px solid #191919", boxShadow: "3px 3px 0 #191919", fontWeight: 700, cursor: "pointer" }}>
                Clear Query
              </button>
            </div>
          </div>

          {error && (
            <div style={{ background: "#ff4549", color: "#fffefa", border: "2px solid #191919", padding: "0.75rem", marginBottom: "1rem", fontWeight: 700 }}>
              {error}
            </div>
          )}

          {validation && (
            <div style={{ background: "#fffefa", border: "2px solid #191919", boxShadow: "3px 3px 0 #191919", padding: "0.9rem", marginBottom: "1rem" }}>
              <h3 style={{ margin: "0 0 0.4rem", fontSize: "0.95rem" }}>Query Validation Result</h3>
              <pre style={{ margin: 0, fontSize: "0.8rem", overflow: "auto" }}>{JSON.stringify(validation, null, 2)}</pre>
            </div>
          )}

          {result && (
            <div style={{ background: "#fffefa", border: "2px solid #191919", boxShadow: "3px 3px 0 #191919", padding: "0.9rem" }}>
              <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "space-between", gap: "0.5rem", marginBottom: "0.6rem", fontSize: "0.84rem" }}>
                <strong>Status: {result.status} • {result.rows_returned} rows • {result.elapsed_seconds}s</strong>
                <span>Masking Activity: <code>{JSON.stringify(result.masking_action_counts)}</code></span>
                <Link href="/audit" style={{ fontWeight: 700, color: "#575bf5" }}>View Audit Trail →</Link>
              </div>
              <div style={{ fontSize: "0.76rem", color: "#555", fontFamily: "monospace", marginBottom: "0.5rem" }}>
                request_id={result.request_id} • db={result.database_id} • role={result.role}
              </div>
              {result.error_reason && (
                <div style={{ color: "#ff4549", fontWeight: 700, marginBottom: "0.5rem" }}>
                  {result.error_code}: {result.error_reason}
                </div>
              )}
              {result.rows.length > 0 && (
                <div style={{ overflowX: "auto" }}>
                  <table style={{ width: "100%", borderCollapse: "collapse", fontSize: "0.84rem", fontFamily: "monospace" }}>
                    <thead>
                      <tr style={{ borderBottom: "2px solid #191919", textAlign: "left" }}>
                        {result.columns.map((c) => (
                          <th key={c} style={{ padding: "0.4rem" }}>{c}</th>
                        ))}
                      </tr>
                    </thead>
                    <tbody>
                      {result.rows.map((row, idx) => (
                        <tr key={idx} style={{ borderBottom: "1px solid #ddd" }}>
                          {result.columns.map((c) => (
                            <td key={c} style={{ padding: "0.4rem" }}>{String(row[c] ?? "NULL")}</td>
                          ))}
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </AppShell>
  );
}
