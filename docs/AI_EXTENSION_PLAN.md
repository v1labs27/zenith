# PRIVORA — Future AI Extension Plan

Based on verified `saffron_bank.db` dataset characteristics (Phase 01):

1. **Unstructured Free-Text PII (`NERExtractor`)**: `support_tickets.ticket_text`, `support_tickets.notes`, `transactions.narration`, `loan_applications.remarks`, `kyc_records.kyc_meta`, and `accounts.extra_info` contain free-text where regex alone can miss context-dependent entities.
2. **Ambiguous Column Names (`Detector` / Semantic Classification)**: `loan_applications.col_7` (90.9% NULL) and `accounts.extra_info` (95.9% NULL) benefit from semantic classification when column names are non-descriptive.
3. **Anomaly Detection (`AnomalyDetector`)**: `transactions` (100,000 rows) and query audit logs can support future anomaly/exfiltration detection.
4. **Risk Scoring & Policy Recommendations (`RiskScorer`, `PolicyRecommender`)**: Future AI-assisted risk scoring and policy suggestions.

All future AI components must implement `backend/app/ai/interfaces.py`, remain gated by `AIFeatureFlags`, fail closed to deterministic rules, and never transmit raw sensitive banking data externally without explicit authorization.
