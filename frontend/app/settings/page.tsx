"use client";

import React, { useEffect, useState } from "react";
import { useAuth, useClerk, useUser } from "@clerk/nextjs";
import { AppShell } from "@/components/AppShell";
import { apiFetch, AuthMeResponse } from "@/lib/api";

export default function SettingsPage() {
  const { getToken } = useAuth();
  const { signOut } = useClerk();
  const { user } = useUser();
  const [me, setMe] = useState<AuthMeResponse | null>(null);

  useEffect(() => {
    (async () => {
      try {
        const tok = await getToken();
        const res = await apiFetch<AuthMeResponse>("/api/v1/auth/me", tok);
        setMe(res);
      } catch {}
    })();
  }, [getToken]);

  return (
    <AppShell title="Settings" subtitle="Authenticated Clerk session & PRIVORA role profile">
      <div style={{ background: "#fffefa", border: "2px solid #191919", boxShadow: "3px 3px 0 #191919", padding: "1rem", maxWidth: 560 }}>
        <p><strong>Email:</strong> {user?.primaryEmailAddress?.emailAddress || "—"}</p>
        <p><strong>Clerk Subject:</strong> <code>{me?.user_id || "—"}</code></p>
        <p><strong>Assigned Role:</strong> {me?.role || "Pending / Unassigned"}</p>
        <p><strong>Authorized Databases:</strong> {me?.authorized_databases.join(", ") || "—"}</p>
        <button
          type="button"
          onClick={() => signOut({ redirectUrl: "/sign-in" })}
          style={{ marginTop: "0.5rem", padding: "0.5rem 1rem", background: "#ff4549", color: "#fffefa", border: "2px solid #191919", boxShadow: "3px 3px 0 #191919", fontWeight: 700, cursor: "pointer" }}
        >
          Sign Out
        </button>
      </div>
    </AppShell>
  );
}
