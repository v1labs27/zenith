# PRIVORA — Detection Algorithms & Scoring Formula

## Algorithms

- **Metadata Normalization**: Lowercases, trims, and normalizes separators (`[\s\-]+` -> `_`) against alias dictionaries.
- **Regex Detection**: Bounded-length (`MAX_INPUT_LEN = 2048`) compiled regexes for Aadhaar, PAN, SSN, Payment Cards, Email, Indian/US Phone, and ISO DOB.
- **Checksum & Format Validation (`validators.py`)**:
  - `luhn_check`: 13–19 digit payment card Luhn checksum.
  - `verhoeff_check`: 12-digit Aadhaar Verhoeff checksum (records synthetic failures as conflicting evidence without discarding the candidate).
  - `pan_format_check` / `ssn_format_check`: Structural format checks.

## Heuristic Scoring Formula

- Each detector emits `EvidenceItem(weight)` (`metadata`: `0.45`, `regex`: `0.15 + 0.40 * match_ratio` capped at `0.55`, `context`: `0.75`, `free_text`: `0.70`).
- `aggregate_evidence()` sums weights per `InformationType`, selects the highest-scoring `primary_type`, and clamps `evidence_score` to `[0.0, 1.0]`.
- `review_required = True` when `conflicts` exist or `evidence_score < 0.45` or `non_null_count == 0`.
