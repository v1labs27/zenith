"use client";

import React, { useCallback, useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { useAuth, useClerk } from "@clerk/nextjs";
import { apiFetch } from "@/lib/api";

const ROLES = [
  { id: "Support", desc: "Customer support workspace with partial PII masking" },
  { id: "Analyst", desc: "Analytics workspace with redacted PII and HMAC-hashed IDs" },
  { id: "Auditor", desc: "Audit trail & compliance workspace" },
  { id: "Admin", desc: "Administrative workspace & user management" },
];

export default function OnboardingPage() {
  const { getToken } = useAuth();
  const { signOut } = useClerk();
  const router = useRouter();
  const [requestedRole, setRequestedRole] = useState("Support");
  const [invitationToken, setInvitationToken] = useState("");
  const [statusMsg, setStatusMsg] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const checkStatus = useCallback(async () => {
    try {
      const tok = await getToken();
      if (!tok) return;
      const st = await apiFetch<{ registered: boolean; status: string }>("/api/v1/auth/status", tok);
      if (st.registered && st.status === "ACTIVE") {
        router.replace("/");
      } else if (st.registered && st.status === "PENDING") {
        setStatusMsg("Your registration is pending administrator approval.");
      }
    } catch {}
  }, [getToken, router]);

  useEffect(() => {
    checkStatus();
  }, [checkStatus]);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setLoading(true);
    setError(null);
    try {
      const tok = await getToken();
      const res = await apiFetch<{ status: string }>("/api/v1/auth/onboard", tok, {
        method: "POST",
        body: JSON.stringify({
          requested_role: requestedRole,
          invitation_token: invitationToken.trim() || null,
        }),
      });
      if (res.status === "ACTIVE") {
        router.replace("/");
      } else {
        setStatusMsg("Account registered! Your requested role is pending administrator approval.");
      }
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : "Onboarding failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div style={{ minHeight: "100vh", display: "grid", placeItems: "center", background: "#f8f7f0", padding: "1rem" }}>
      <form
        onSubmit={handleSubmit}
        style={{
          width: "100%",
          maxWidth: 480,
          background: "#fffefa",
          border: "2px solid #191919",
          boxShadow: "4px 4px 0 #191919",
          padding: "1.5rem",
        }}
      >
        <h1 style={{ margin: "0 0 0.4rem", fontSize: "1.3rem", fontWeight: 800 }}>PRIVORA Workspace Onboarding</h1>
        <p style={{ margin: "0 0 1rem", fontSize: "0.85rem", color: "#555" }}>
          Select your intended role. Privileges are activated only via invitation or administrator approval.
        </p>

        <label style={{ display: "block", fontWeight: 700, fontSize: "0.85rem", marginBottom: "0.35rem" }}>Requested Role</label>
        <select
          value={requestedRole}
          onChange={(e) => setRequestedRole(e.target.value)}
          style={{ width: "100%", padding: "0.5rem", border: "2px solid #191919", background: "#fffefa", marginBottom: "0.75rem" }}
        >
          {ROLES.map((r) => (
            <option key={r.id} value={r.id}>{r.id} — {r.desc}</option>
          ))}
        </select>

        <label style={{ display: "block", fontWeight: 700, fontSize: "0.85rem", marginBottom: "0.35rem" }}>Invitation Token (Optional)</label>
        <input
          type="text"
          placeholder="priv_inv_..."
          value={invitationToken}
          onChange={(e) => setInvitationToken(e.target.value)}
          style={{ width: "100%", padding: "0.5rem", border: "2px solid #191919", fontFamily: "monospace", marginBottom: "1rem" }}
        />

        {error && <div style={{ background: "#ff4549", color: "#fffefa", border: "2px solid #191919", padding: "0.6rem", marginBottom: "0.75rem", fontWeight: 700 }}>{error}</div>}
        {statusMsg && <div style={{ background: "#ffd426", border: "2px solid #191919", padding: "0.6rem", marginBottom: "0.75rem", fontWeight: 700 }}>{statusMsg}</div>}

        <button
          type="submit"
          disabled={loading}
          style={{ width: "100%", padding: "0.6rem", background: "#575bf5", color: "#fffefa", border: "2px solid #191919", boxShadow: "3px 3px 0 #191919", fontWeight: 800, cursor: "pointer", marginBottom: "0.6rem" }}
        >
          {loading ? "Submitting..." : "Complete Onboarding"}
        </button>
        <div style={{ display: "flex", gap: "0.5rem" }}>
          <button
            type="button"
            onClick={checkStatus}
            style={{ flex: 1, padding: "0.45rem", background: "#79dca6", border: "2px solid #191919", boxShadow: "3px 3px 0 #191919", fontWeight: 700, cursor: "pointer" }}
          >
            Refresh Access Status
          </button>
          <button
            type="button"
            onClick={() => signOut({ redirectUrl: "/sign-in" })}
            style={{ flex: 1, padding: "0.45rem", background: "#fffefa", border: "2px solid #191919", boxShadow: "3px 3px 0 #191919", fontWeight: 700, cursor: "pointer" }}
          >
            Sign Out
          </button>
        </div>
      </form>
    </div>
  );
}
