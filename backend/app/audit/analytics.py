"""Audit analytics differentiating event counts from unique request lifecycles."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import Dict, List, Set

from backend.app.audit.events import AuditEventType
from backend.app.audit.models import AuditAnalyticsSummary, AuditEventRecord

_TERMINAL_EVENTS = {
    AuditEventType.RESPONSE_READY,
    AuditEventType.QUERY_DENIED,
    AuditEventType.QUERY_EXECUTION_FAILED,
    AuditEventType.MASKING_FAILED,
}


def compute_audit_analytics(events: List[AuditEventRecord]) -> AuditAnalyticsSummary:
    """Compute actual analytics from persisted AuditEventRecord list."""
    by_req: Dict[str, List[AuditEventRecord]] = defaultdict(list)
    for ev in events:
        by_req[ev.request_id].append(ev)

    approved = 0
    denied = 0
    failed = 0
    incomplete = 0
    masking_dist: Counter[str] = Counter()
    protected_cells = 0
    role_counts: Counter[str] = Counter()
    table_counts: Counter[str] = Counter()
    durations: List[float] = []
    violations = 0

    for req_id, req_events in by_req.items():
        types: Set[AuditEventType] = {e.event_type for e in req_events}
        first = req_events[0]
        if first.role:
            role_counts[first.role] += 1
        for tbl in first.referenced_tables:
            table_counts[tbl] += 1

        if AuditEventType.SECURITY_VIOLATION in types:
            violations += 1

        if not (types & _TERMINAL_EVENTS):
            incomplete += 1
        elif AuditEventType.QUERY_DENIED in types:
            denied += 1
        elif AuditEventType.QUERY_EXECUTION_FAILED in types or AuditEventType.MASKING_FAILED in types:
            failed += 1
        elif AuditEventType.RESPONSE_READY in types:
            approved += 1

        for e in req_events:
            if e.event_type == AuditEventType.MASKING_APPLIED:
                for act, cnt in e.masking_action_counts.items():
                    masking_dist[act] += cnt
                    protected_cells += cnt
            if e.event_type in _TERMINAL_EVENTS and e.execution_duration_s > 0:
                durations.append(e.execution_duration_s)

    avg_dur = round(sum(durations) / len(durations), 4) if durations else 0.0
    return AuditAnalyticsSummary(
        total_events=len(events),
        unique_requests=len(by_req),
        approved_requests=approved,
        denied_requests=denied,
        failed_requests=failed,
        incomplete_requests=incomplete,
        masking_action_distribution=dict(masking_dist),
        total_protected_cells=protected_cells,
        activity_by_role=dict(role_counts),
        frequently_accessed_tables=dict(table_counts.most_common(10)),
        average_execution_duration_s=avg_dur,
        security_violation_count=violations,
    )
