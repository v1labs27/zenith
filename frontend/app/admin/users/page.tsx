"use client";

import React, { useCallback, useEffect, useState } from "react";
import { useAuth } from "@clerk/nextjs";
import { AppShell } from "@/components/AppShell";
import { apiFetch } from "@/lib/api";

interface UserRow {
  clerk_subject: string;
  requested_role: string;
  authorized_role: string | null;
  status: string;
  authorized_databases: string[];
  created_at: string;
}

export default function AdminUsersPage() {
  const { getToken } = useAuth();
  const [users, setUsers] = useState<UserRow[]>([]);
  const [inviteRole, setInviteRole] = useState("Support");
  const [issuedToken, setIssuedToken] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const loadUsers = useCallback(async () => {
    try {
      const tok = await getToken();
      const res = await apiFetch<{ users: UserRow[] }>("/api/v1/admin/users", tok);
      setUsers(res.users);
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : "Forbidden");
    }
  }, [getToken]);

  useEffect(() => {
    loadUsers();
  }, [loadUsers]);

  async function issueInvite() {
    try {
      const tok = await getToken();
      const res = await apiFetch<{ invitation_token: string }>("/api/v1/admin/invitations", tok, {
        method: "POST",
        body: JSON.stringify({ role: inviteRole, authorized_databases: ["sqlite_saffron", "postgres_privora"] }),
      });
      setIssuedToken(res.invitation_token);
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : "Failed to issue invitation");
    }
  }

  async function approve(sub: string, role: string) {
    const tok = await getToken();
    await apiFetch(`/api/v1/admin/users/${sub}/approve`, tok, {
      method: "POST",
      body: JSON.stringify({ role, authorized_databases: ["sqlite_saffron", "postgres_privora"] }),
    });
    loadUsers();
  }

  async function revoke(sub: string) {
    const tok = await getToken();
    await apiFetch(`/api/v1/admin/users/${sub}/revoke`, tok, { method: "POST" });
    loadUsers();
  }

  return (
    <AppShell title="User Management" subtitle="Administrator role approvals, revocations, and invitations">
      {error && <div style={{ background: "#ffd426", border: "2px solid #191919", padding: "0.75rem", marginBottom: "1rem", fontWeight: 700 }}>{error}</div>}
      <div style={{ background: "#fffefa", border: "2px solid #191919", boxShadow: "3px 3px 0 #191919", padding: "1rem", marginBottom: "1rem", display: "flex", gap: "0.75rem", alignItems: "center" }}>
        <select value={inviteRole} onChange={(e) => setInviteRole(e.target.value)} style={{ padding: "0.45rem", border: "2px solid #191919" }}>
          <option value="Support">Support</option>
          <option value="Analyst">Analyst</option>
          <option value="Auditor">Auditor</option>
          <option value="Admin">Admin</option>
        </select>
        <button type="button" onClick={issueInvite} style={{ padding: "0.45rem 0.9rem", background: "#575bf5", color: "#fffefa", border: "2px solid #191919", boxShadow: "3px 3px 0 #191919", fontWeight: 700, cursor: "pointer" }}>
          Issue Invitation
        </button>
        {issuedToken && <code style={{ fontSize: "0.8rem", background: "#79dca6", padding: "0.3rem 0.5rem", border: "1px solid #191919" }}>{issuedToken}</code>}
      </div>

      <div style={{ background: "#fffefa", border: "2px solid #191919", boxShadow: "3px 3px 0 #191919", padding: "0.9rem", overflowX: "auto" }}>
        <table style={{ width: "100%", borderCollapse: "collapse", fontSize: "0.82rem" }}>
          <thead>
            <tr style={{ borderBottom: "2px solid #191919", textAlign: "left" }}>
              <th style={{ padding: "0.4rem" }}>Clerk Subject</th>
              <th style={{ padding: "0.4rem" }}>Requested</th>
              <th style={{ padding: "0.4rem" }}>Authorized</th>
              <th style={{ padding: "0.4rem" }}>Status</th>
              <th style={{ padding: "0.4rem" }}>Databases</th>
              <th style={{ padding: "0.4rem" }}>Registered</th>
              <th style={{ padding: "0.4rem" }}>Actions</th>
            </tr>
          </thead>
          <tbody>
            {users.map((u) => (
              <tr key={u.clerk_subject} style={{ borderBottom: "1px solid #ddd" }}>
                <td style={{ padding: "0.4rem", fontFamily: "monospace" }}>{u.clerk_subject}</td>
                <td style={{ padding: "0.4rem" }}>{u.requested_role}</td>
                <td style={{ padding: "0.4rem", fontWeight: 700 }}>{u.authorized_role || "—"}</td>
                <td style={{ padding: "0.4rem", fontWeight: 700 }}>{u.status}</td>
                <td style={{ padding: "0.4rem", fontFamily: "monospace" }}>{u.authorized_databases.join(", ") || "—"}</td>
                <td style={{ padding: "0.4rem", fontFamily: "monospace" }}>{u.created_at.slice(0, 10)}</td>
                <td style={{ padding: "0.4rem", display: "flex", gap: "0.4rem" }}>
                  <button type="button" onClick={() => approve(u.clerk_subject, u.requested_role)} style={{ padding: "0.2rem 0.5rem", background: "#79dca6", border: "1px solid #191919", cursor: "pointer", fontWeight: 700 }}>Approve</button>
                  <button type="button" onClick={() => revoke(u.clerk_subject)} style={{ padding: "0.2rem 0.5rem", background: "#ff4549", color: "#fff", border: "1px solid #191919", cursor: "pointer", fontWeight: 700 }}>Reject / Revoke</button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </AppShell>
  );
}
