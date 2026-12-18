import type { Metadata } from "next";
import { ClerkProvider } from "@clerk/nextjs";
import "../privora-theme/theme.css";

export const metadata: Metadata = {
  title: "PRIVORA — Deterministic Data Privacy & PII Masking Gateway",
  description: "BFSI-01 Smart Data Masking System for PII Protection",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <ClerkProvider>
      <html lang="en">
        <body className="privora-theme">{children}</body>
      </html>
    </ClerkProvider>
  );
}
