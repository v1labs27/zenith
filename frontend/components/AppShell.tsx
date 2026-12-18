"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useAuth, useClerk, useUser } from "@clerk/nextjs";
import {
  Activity,
  BarChart3,
  Database,
  FileSearch,
  LayoutDashboard,
  Lock,
  LogOut,
  Search,
  Settings,
  Shield,
  Terminal,
} from "lucide-react";
import { apiFetch, AuthMeResponse } from "@/lib/api";

const NAV_GROUPS = [
  {
    label: "MAIN",
    items: [
      { href: "/", label: "Dashboard", icon: LayoutDashboard },
      { href: "/databases", label: "Databases", icon: Database },
      { href: "/sql-workspace", label: "SQL Workspace", icon: Terminal },
    ],
  },
  {
    label: "DATA PRIVACY",
    items: [
      { href: "/schema", label: "Schema Explorer", icon: FileSearch },
      { href: "/discovery", label: "PII Discovery", icon: Search },
      { href: "/catalog", label: "Sensitivity Catalog", icon: Shield },
      { href: "/policies", label: "Privacy Policies", icon: Lock },
    ],
  },
  {
    label: "SECURITY",
    items: [
      { href: "/audit", label: "Audit Trail", icon: Activity },
      { href: "/analytics", label: "Analytics", icon: BarChart3 },
    ],
  },
  {
    label: "SYSTEM",
    items: [
      { href: "/admin/users", label: "User Management", icon: Shield },
      { href: "/settings", label: "Settings", icon: Settings },
    ],
  },
];

export function AppShell({
  title,
  subtitle,
  children,
}: {
  title: string;
  subtitle?: string;
  children: React.ReactNode;
}) {
  const pathname = usePathname();
  const { getToken } = useAuth();
  const { signOut } = useClerk();
  const { user } = useUser();
  const [me, setMe] = useState<AuthMeResponse | null>(null);
  const [authError, setAuthError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    (async () => {
      try {
        const tok = await getToken();
        if (!tok) return;
        const data = await apiFetch<AuthMeResponse>("/api/v1/auth/me", tok);
        if (active) {
          setMe(data);
          setAuthError(null);
        }
      } catch (err: unknown) {
        if (active) {
          setAuthError(err instanceof Error ? err.message : "Unauthorized");
        }
      }
    })();
    return () => {
      active = false;
    };
  }, [getToken]);

  return (
    <div style={{ display: "flex", minHeight: "100vh", background: "var(--bg-canvas, #f8f7f0)" }}>
      <aside
        style={{
          width: 248,
          background: "var(--bg-panel, #fffefa)",
          borderRight: "2px solid #191919",
          display: "flex",
          flexDirection: "column",
          justifyContent: "space-between",
          padding: "1rem 0.85rem",
        }}
      >
        <div>
          <div
            style={{
              display: "flex",
              alignItems: "center",
              gap: "0.6rem",
              padding: "0.5rem 0.6rem",
              marginBottom: "1rem",
              border: "2px solid #191919",
              boxShadow: "3px 3px 0 #191919",
              background: "#ffd426",
              fontWeight: 800,
              fontSize: "1rem",
              letterSpacing: "0.03em",
            }}
          >
            <Shield size={18} />
            <span>PRIVORA</span>
          </div>

          {NAV_GROUPS.map((grp) => (
            <div key={grp.label} style={{ marginBottom: "0.9rem" }}>
              <div
                style={{
                  fontSize: "0.68rem",
                  fontWeight: 700,
                  letterSpacing: "0.08em",
                  color: "#555",
                  padding: "0 0.5rem 0.3rem",
                }}
              >
                {grp.label}
              </div>
              {grp.items
                .filter((item) => item.href !== "/admin/users" || me?.role === "Admin")
                .map((item) => {
                const Icon = item.icon;
                const isActive = pathname === item.href;
                return (
                  <Link
                    key={item.href}
                    href={item.href}
                    style={{
                      display: "flex",
                      alignItems: "center",
                      gap: "0.55rem",
                      padding: "0.45rem 0.6rem",
                      marginBottom: "0.25rem",
                      fontSize: "0.84rem",
                      fontWeight: isActive ? 700 : 500,
                      textDecoration: "none",
                      color: isActive ? "#fffefa" : "#191919",
                      background: isActive ? "#ff4549" : "transparent",
                      border: isActive ? "2px solid #191919" : "2px solid transparent",
                      boxShadow: isActive ? "3px 3px 0 #191919" : "none",
                      borderRadius: "3px",
                    }}
                  >
                    <Icon size={15} />
                    <span>{item.label}</span>
                  </Link>
                );
              })}
            </div>
          ))}
        </div>

        <div style={{ display: "flex", flexDirection: "column", gap: "0.5rem" }}>
          <div
            style={{
              background: "#79dca6",
              border: "2px solid #191919",
              boxShadow: "3px 3px 0 #191919",
              padding: "0.6rem",
              borderRadius: "3px",
              fontSize: "0.78rem",
            }}
          >
            <div style={{ fontWeight: 700 }}>{user?.primaryEmailAddress?.emailAddress || "Authenticated User"}</div>
            <div style={{ marginTop: "0.15rem" }}>
              Role: <strong>{me?.role || (authError ? "Pending / Unassigned" : "Loading...")}</strong>
            </div>
          </div>
          <button
            type="button"
            onClick={() => signOut({ redirectUrl: "/sign-in" })}
            style={{
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              gap: "0.4rem",
              padding: "0.45rem",
              background: "#fffefa",
              border: "2px solid #191919",
              boxShadow: "3px 3px 0 #191919",
              fontWeight: 700,
              fontSize: "0.8rem",
              cursor: "pointer",
            }}
          >
            <LogOut size={14} />
            <span>Sign Out</span>
          </button>
        </div>
      </aside>

      <main style={{ flex: 1, padding: "1.25rem 1.5rem", overflowX: "auto" }}>
        <header
          style={{
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            marginBottom: "1.25rem",
            paddingBottom: "0.75rem",
            borderBottom: "2px solid #191919",
          }}
        >
          <div>
            <h1 style={{ margin: 0, fontSize: "1.4rem", fontWeight: 800 }}>{title}</h1>
            {subtitle && <p style={{ margin: "0.2rem 0 0", fontSize: "0.85rem", color: "#555" }}>{subtitle}</p>}
          </div>
          <Link
            href="/sql-workspace"
            style={{
              padding: "0.5rem 0.9rem",
              background: "#575bf5",
              color: "#fffefa",
              border: "2px solid #191919",
              boxShadow: "3px 3px 0 #191919",
              fontWeight: 700,
              fontSize: "0.82rem",
              textDecoration: "none",
              borderRadius: "3px",
            }}
          >
            Open SQL Workspace
          </Link>
        </header>

        {authError ? (
          <div
            style={{
              background: "#ffd426",
              border: "2px solid #191919",
              boxShadow: "3px 3px 0 #191919",
              padding: "1rem",
              marginBottom: "1rem",
              fontWeight: 600,
            }}
          >
            Access Pending / Unauthorized: {authError}
          </div>
        ) : null}

        {children}
      </main>
    </div>
  );
}
