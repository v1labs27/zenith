"""PRIVORA FastAPI v1 Application with Clerk Authentication."""

from __future__ import annotations

import os
import time
from collections import defaultdict
from pathlib import Path
from typing import Dict, List, Optional

from fastapi import Depends, FastAPI, HTTPException, Query, Request, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from backend.app.adapters.registry import get_database_adapter
from backend.app.audit.engine import AuditEngine
from backend.app.audit.repository import AuditRepository
from backend.app.auth.dependencies import get_current_user_context, get_verified_identity
from backend.app.auth.models import AuthenticatedIdentity, ClerkConfig
from backend.app.auth.role_resolver import RoleAssignmentStore
from backend.app.auth.token_verifier import ClerkJWKSClient
from backend.app.auth.user_repository import UserRepository
from backend.app.classification.catalog import SensitivityCatalog
from backend.app.classification.engine import ClassificationEngine
from backend.app.classification.repository import CatalogRepository
from backend.app.core.config import DatabaseConfig, DatabaseEngine
from backend.app.core.execution_service import ProtectedQueryExecutionService
from backend.app.core.schema_discovery import SchemaDiscoveryEngine
from backend.app.detection.engine import DetectionEngine
from backend.app.policies.engine import PolicyEngine
from backend.app.policies.loader import PolicyLoader
from backend.app.policies.roles import Role, UserContext
from backend.app.security.engine import SQLSecurityEngine

ROOT = Path(__file__).resolve().parents[3]


def _load_dotenv_if_present() -> None:
    env_file = ROOT / ".env"
    if not env_file.is_file():
        return
    for line in env_file.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip())


_load_dotenv_if_present()
CATALOG_DB = ROOT / "data/metadata/privora_catalog.db"
AUDIT_DB = ROOT / "data/metadata/privora_audit.db"
POLICY_FILE = ROOT / "config/policy_rules.json"
ROLE_FILE = ROOT / "config/role_assignments.json"

_RATE_BUCKETS: Dict[str, List[float]] = defaultdict(list)


def _check_rate_limit(user_id: str, max_per_minute: int = 60) -> None:
    now = time.monotonic()
    window = [t for t in _RATE_BUCKETS[user_id] if now - t < 60.0]
    if len(window) >= max_per_minute:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail={"error_code": "RATE_LIMITED", "message": "Request rate limit exceeded."},
        )
    window.append(now)
    _RATE_BUCKETS[user_id] = window


def _approved_db_configs() -> Dict[str, DatabaseConfig]:
    configs: Dict[str, DatabaseConfig] = {
        "sqlite_saffron": DatabaseConfig(
            engine=DatabaseEngine.SQLITE,
            sqlite_path=ROOT / "data/source/B1_Smart_Data_Masking_PII/sql/sqlite/saffron_bank.db",
        )
    }
    if os.getenv("PRIVORA_PG_DATABASE") and os.getenv("PRIVORA_PG_USER"):
        configs["postgres_privora"] = DatabaseConfig(
            engine=DatabaseEngine.POSTGRESQL,
            pg_host=os.getenv("PRIVORA_PG_HOST", "localhost"),
            pg_port=int(os.getenv("PRIVORA_PG_PORT", "5432")),
            pg_database=os.getenv("PRIVORA_PG_DATABASE"),
            pg_user=os.getenv("PRIVORA_PG_USER"),
            pg_password=os.getenv("PRIVORA_PG_PASSWORD"),
        )
    return configs


def _get_authorized_db_config(db_id: str, user: UserContext) -> DatabaseConfig:
    configs = _approved_db_configs()
    if db_id not in configs:
        raise HTTPException(status_code=404, detail={"error_code": "UNKNOWN_DATABASE", "message": "Database not found."})
    if user.authorized_databases and db_id not in user.authorized_databases:
        raise HTTPException(status_code=403, detail={"error_code": "UNAUTHORIZED_DATABASE", "message": "Database access denied."})
    return configs[db_id]


class QueryPayload(BaseModel):
    database_id: str = Field(default="sqlite_saffron")
    sql: str = Field(min_length=1, max_length=4096)


class OnboardPayload(BaseModel):
    requested_role: Role
    invitation_token: Optional[str] = Field(default=None, max_length=256)


class ApproveUserPayload(BaseModel):
    role: Role
    authorized_databases: List[str] = Field(default_factory=lambda: ["sqlite_saffron", "postgres_privora"])


class CreateInvitationPayload(BaseModel):
    role: Role
    authorized_databases: List[str] = Field(default_factory=lambda: ["sqlite_saffron", "postgres_privora"])
    expires_hours: int = Field(default=24, ge=1, le=168)
    max_uses: int = Field(default=1, ge=1, le=50)
    intended_email: Optional[str] = None


def create_app() -> FastAPI:
    app = FastAPI(title="PRIVORA API", version="0.10.0")

    allowed_origins = [o.strip() for o in os.getenv("API_ALLOWED_ORIGINS", "http://localhost:3000").split(",") if o.strip()]
    app.add_middleware(
        CORSMiddleware,
        allow_origins=allowed_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST"],
        allow_headers=["Authorization", "Content-Type"],
    )

    clerk_cfg = ClerkConfig.from_env()
    app.state.clerk_config = clerk_cfg
    app.state.jwks_client = (
        ClerkJWKSClient(clerk_cfg.jwks_url, ttl_seconds=clerk_cfg.jwks_cache_ttl_seconds)
        if clerk_cfg.jwks_url
        else None
    )
    user_repo = UserRepository()
    if ROLE_FILE.is_file():
        user_repo.migrate_from_role_store(RoleAssignmentStore.from_json_file(ROLE_FILE))
    app.state.role_store = user_repo
    app.state.user_repo = user_repo

    @app.get("/api/v1/health")
    def health() -> dict:
        return {"status": "ok", "version": "0.10.0"}

    @app.get("/api/v1/auth/me")
    def auth_me(user: UserContext = Depends(get_current_user_context)) -> dict:
        return {
            "user_id": user.user_id,
            "role": user.role.value,
            "authorized_databases": user.authorized_databases,
        }

    @app.get("/api/v1/databases")
    def list_databases(user: UserContext = Depends(get_current_user_context)) -> dict:
        configs = _approved_db_configs()
        permitted = [
            {"database_id": k, "engine": v.engine.value}
            for k, v in configs.items()
            if not user.authorized_databases or k in user.authorized_databases
        ]
        return {"databases": permitted}

    @app.get("/api/v1/schema")
    def get_schema(
        database_id: str = Query(default="sqlite_saffron"),
        user: UserContext = Depends(get_current_user_context),
    ) -> dict:
        _check_rate_limit(user.user_id)
        cfg = _get_authorized_db_config(database_id, user)
        adapter = get_database_adapter(cfg)
        try:
            schema = SchemaDiscoveryEngine(adapter).discover_schema()
            return schema.model_dump(mode="json")
        finally:
            adapter.disconnect()

    @app.post("/api/v1/scan")
    def run_scan(
        database_id: str = Query(default="sqlite_saffron"),
        sample_limit: int = Query(default=25, ge=1, le=200),
        user: UserContext = Depends(get_current_user_context),
    ) -> dict:
        _check_rate_limit(user.user_id, max_per_minute=10)
        if user.role not in {Role.ADMIN, Role.AUDITOR}:
            raise HTTPException(status_code=403, detail={"error_code": "FORBIDDEN", "message": "Scan requires Admin or Auditor role."})
        cfg = _get_authorized_db_config(database_id, user)
        adapter = get_database_adapter(cfg)
        try:
            det = DetectionEngine(adapter).scan(sample_limit=sample_limit)
            summary = ClassificationEngine(repository=CatalogRepository(db_path=CATALOG_DB)).classify(det)
            return summary.model_dump(mode="json", exclude={"classifications"})
        finally:
            adapter.disconnect()

    @app.get("/api/v1/catalog")
    def get_catalog(
        limit: int = Query(default=50, ge=1, le=500),
        offset: int = Query(default=0, ge=0),
        user: UserContext = Depends(get_current_user_context),
    ) -> dict:
        _check_rate_limit(user.user_id)
        items = CatalogRepository(db_path=CATALOG_DB).load_all()
        page = items[offset : offset + limit]
        return {"total": len(items), "items": [c.model_dump(mode="json") for c in page]}

    @app.get("/api/v1/policies")
    def get_policies(user: UserContext = Depends(get_current_user_context)) -> dict:
        _check_rate_limit(user.user_id)
        cfg = PolicyLoader(POLICY_FILE).load()
        role_rules = [r.model_dump(mode="json") for r in cfg.rules if r.role == user.role]
        return {"policy_version": cfg.policy_version, "role": user.role.value, "rules": role_rules}

    @app.post("/api/v1/query/validate")
    def validate_query(
        payload: QueryPayload,
        user: UserContext = Depends(get_current_user_context),
    ) -> dict:
        _check_rate_limit(user.user_id)
        cfg = _get_authorized_db_config(payload.database_id, user)
        adapter = get_database_adapter(cfg)
        try:
            schema = SchemaDiscoveryEngine(adapter).discover_schema()
            catalog = SensitivityCatalog(classifications=CatalogRepository(db_path=CATALOG_DB).load_all())
            pol = PolicyLoader(POLICY_FILE).load()
            scoped_user = user.model_copy(update={"authorized_databases": [schema.database_id]})
            plan = SQLSecurityEngine(schema=schema, catalog=catalog, policy_engine=PolicyEngine(pol, catalog)).validate_query(
                payload.sql, user=scoped_user
            )
            return {
                "request_id": plan.request_id,
                "approved": plan.approved,
                "rejection_code": plan.rejection_code.value if plan.rejection_code else None,
                "rejection_reason": plan.rejection_reason,
                "resolved_tables": plan.resolved_tables,
                "decisions": [
                    {"table": d.table_name, "column": d.column_name, "action": d.action.value}
                    for d in plan.decisions
                ],
            }
        finally:
            adapter.disconnect()

    @app.post("/api/v1/query/execute")
    def execute_query(
        payload: QueryPayload,
        user: UserContext = Depends(get_current_user_context),
    ) -> dict:
        _check_rate_limit(user.user_id)
        cfg = _get_authorized_db_config(payload.database_id, user)
        adapter = get_database_adapter(cfg)
        try:
            schema = SchemaDiscoveryEngine(adapter).discover_schema()
            catalog = SensitivityCatalog(classifications=CatalogRepository(db_path=CATALOG_DB).load_all())
            pol = PolicyLoader(POLICY_FILE).load()
            sec = SQLSecurityEngine(schema=schema, catalog=catalog, policy_engine=PolicyEngine(pol, catalog))
            audit = AuditEngine(repository=AuditRepository(db_path=AUDIT_DB))
            svc = ProtectedQueryExecutionService(adapter=adapter, security_engine=sec, audit_engine=audit)
            scoped_user = user.model_copy(update={"authorized_databases": [schema.database_id]})
            resp, _ = svc.execute(payload.sql, user=scoped_user)
            return resp.model_dump(mode="json")
        finally:
            adapter.disconnect()

    @app.get("/api/v1/audit")
    def get_audit(
        limit: int = Query(default=50, ge=1, le=200),
        user: UserContext = Depends(get_current_user_context),
    ) -> dict:
        _check_rate_limit(user.user_id)
        repo = AuditRepository(db_path=AUDIT_DB)
        role_filter = None if user.role in {Role.ADMIN, Role.AUDITOR} else user.role.value
        events = repo.query_events(role=role_filter, limit=limit)
        return {"events": [e.model_dump(mode="json") for e in events]}

    @app.get("/api/v1/analytics")
    def get_analytics(user: UserContext = Depends(get_current_user_context)) -> dict:
        _check_rate_limit(user.user_id)
        if user.role not in {Role.ADMIN, Role.AUDITOR}:
            raise HTTPException(status_code=403, detail={"error_code": "FORBIDDEN", "message": "Analytics requires Admin or Auditor role."})
        return AuditEngine(repository=AuditRepository(db_path=AUDIT_DB)).get_analytics().model_dump(mode="json")

    @app.post("/api/v1/auth/onboard")
    def onboard_user(
        payload: OnboardPayload,
        identity: AuthenticatedIdentity = Depends(get_verified_identity),
    ) -> dict:
        _check_rate_limit(identity.subject, max_per_minute=20)
        repo: UserRepository = app.state.user_repo
        try:
            rec = repo.onboard_user(
                clerk_subject=identity.subject,
                requested_role=payload.requested_role,
                invitation_token=payload.invitation_token,
            )
            return rec.model_dump(mode="json")
        except ValueError as exc:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={"error_code": str(exc), "message": f"Onboarding failed: {exc}"},
            ) from exc

    @app.get("/api/v1/auth/status")
    def auth_status(identity: AuthenticatedIdentity = Depends(get_verified_identity)) -> dict:
        repo: UserRepository = app.state.user_repo
        rec = repo.get_by_subject(identity.subject)
        if rec is None:
            return {"registered": False, "status": "UNREGISTERED"}
        return {"registered": True, **rec.model_dump(mode="json")}

    @app.get("/api/v1/admin/users")
    def admin_list_users(user: UserContext = Depends(get_current_user_context)) -> dict:
        if user.role != Role.ADMIN:
            raise HTTPException(status_code=403, detail={"error_code": "FORBIDDEN", "message": "Admin role required."})
        repo: UserRepository = app.state.user_repo
        return {"users": [u.model_dump(mode="json") for u in repo.list_users()]}

    @app.post("/api/v1/admin/users/{subject}/approve")
    def admin_approve_user(
        subject: str,
        payload: ApproveUserPayload,
        user: UserContext = Depends(get_current_user_context),
    ) -> dict:
        if user.role != Role.ADMIN:
            raise HTTPException(status_code=403, detail={"error_code": "FORBIDDEN", "message": "Admin role required."})
        repo: UserRepository = app.state.user_repo
        rec = repo.approve_user(subject, payload.role, payload.authorized_databases, approved_by=user.user_id)
        if rec is None:
            raise HTTPException(status_code=404, detail={"error_code": "USER_NOT_FOUND", "message": "User not found."})
        return rec.model_dump(mode="json")

    @app.post("/api/v1/admin/users/{subject}/revoke")
    def admin_revoke_user(
        subject: str,
        user: UserContext = Depends(get_current_user_context),
    ) -> dict:
        if user.role != Role.ADMIN:
            raise HTTPException(status_code=403, detail={"error_code": "FORBIDDEN", "message": "Admin role required."})
        repo: UserRepository = app.state.user_repo
        rec = repo.revoke_user(subject, revoked_by=user.user_id)
        if rec is None:
            raise HTTPException(status_code=404, detail={"error_code": "USER_NOT_FOUND", "message": "User not found."})
        return rec.model_dump(mode="json")

    @app.post("/api/v1/admin/invitations")
    def admin_create_invitation(
        payload: CreateInvitationPayload,
        user: UserContext = Depends(get_current_user_context),
    ) -> dict:
        if user.role != Role.ADMIN:
            raise HTTPException(status_code=403, detail={"error_code": "FORBIDDEN", "message": "Admin role required."})
        repo: UserRepository = app.state.user_repo
        raw_tok, inv = repo.create_invitation(
            role=payload.role,
            authorized_databases=payload.authorized_databases,
            created_by=user.user_id,
            expires_hours=payload.expires_hours,
            max_uses=payload.max_uses,
            intended_email=payload.intended_email,
        )
        return {"invitation_token": raw_tok, "invitation": inv.model_dump(mode="json")}

    return app


app = create_app()
