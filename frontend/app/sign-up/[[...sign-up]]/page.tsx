import { SignUp } from "@clerk/nextjs";

export default function SignUpPage() {
  return (
    <div style={{ minHeight: "100vh", display: "grid", placeItems: "center", background: "#f8f7f0" }}>
      <div style={{ border: "2px solid #191919", boxShadow: "4px 4px 0 #191919", background: "#fffefa", padding: "1rem" }}>
        <SignUp forceRedirectUrl="/onboarding" />
      </div>
    </div>
  );
}
