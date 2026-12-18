# AGENTS.md — PRIVORA Development Guidelines

## Non-Negotiable Rules

1. **Read-Only Source Databases**: Original banking databases must **never** be modified.
2. **Deterministic-First Security**: Authentication, authorization, SQL validation, and masking policies must operate deterministically and independently of AI.
3. **AI Isolation (Phase 00)**: Do not install AI libraries, download models, or configure external AI services in `backend/app/ai/` during Phase 00. Future AI components must never bypass security controls or transmit raw sensitive banking data externally without explicit authorization.
4. **Secrets & Environment**: Never commit `.env` files, credentials, API keys, or sensitive banking data. Use `.env.example` for template configuration.
5. **Official UI/UX Design Lock (NEURO — Neo-Brutalist)**: All PRIVORA frontend screens (including future AI) must strictly follow `design/privora-neobrutalism/reference.png` and `design/privora-neobrutalism/DESIGN_SPEC.md`, using `frontend/privora-theme/theme.css` and `components.tsx`. Light warm ivory canvas (`#f8f7f0`), near-white panels (`#fffefa`), 2px near-black outlines (`#191919`), hard 3px bottom-right shadows, small 2–3px corners, and PRIVORA branding. No glassmorphism, dark cybersecurity themes, gradients, or unrelated design systems.
