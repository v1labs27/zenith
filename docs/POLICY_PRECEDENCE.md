# PRIVORA — Policy Precedence (`conflict_resolver.py` & `evaluator.py`)

1. Untrusted `UserContext` (`is_trusted=False`) -> `DENY`.
2. Unauthorized `database_id` -> `DENY`.
3. Missing, `STALE`, or `UNKNOWN` classification -> `DENY`.
4. Explicit `DENY` rule -> `DENY`.
5. Highest `priority` rule; at equal priority, most restrictive (`DENY > REDACT > HASH/PARTIAL > ALLOW`). Equal-priority `HASH` vs `PARTIAL` conflict resolves conservatively to `REDACT`.
6. No matching rule -> `DENY`.
