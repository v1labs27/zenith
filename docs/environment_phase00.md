# PRIVORA Phase 00 Environment & Verification Report

## Host & Architecture

- **OS**: macOS 27.2.1 (Build `26B131`)
- **Architecture**: Apple Silicon (`arm64`, `Darwin 27.2.0`, `RELEASE_ARM64_T8103`)

## Tooling Versions

| Tool | Status | Version |
| :--- | :--- | :--- |
| Python | Available | `Python 3.15.2` |
| pip (system) | Available | `pip 26.2.2` |
| pip (venv) | Available | `pip 26.3.1` |
| Node.js | Available | `v22.13.1` |
| npm | Available | `10.9.2` |
| Git | Available | `git version 2.48.1` |
| SQLite | Available | `3.54.0` |
| PostgreSQL (`psql`) | Available | `psql (PostgreSQL) 18.4 (Homebrew)` |
| Docker | Missing | Not installed |

## Virtual Environment & Dependencies

- **Virtual Environment**: `backend/.venv` (`Python 3.15.2`)
- **Installed Core Packages**:
  - `fastapi==0.168.3`
  - `pydantic==2.14.4`
  - `sqlalchemy==2.1.10`
  - `sqlglot==30.41.0`
  - `uvicorn==0.58.0`
  - `pytest==9.2.0`
- **AI Libraries**: None installed (Phase 00 compliant).

## Verification Results

Command: `backend/.venv/bin/pytest backend/tests -v`

- `backend/tests/test_phase00_env.py::test_core_dependencies_importable` — **PASSED**
- `backend/tests/test_phase00_env.py::test_ai_interfaces_phase00_defaults` — **PASSED**
- `backend/tests/test_phase00_env.py::test_in_memory_sqlite` — **PASSED**
- **Summary**: `3 passed in 1.67s`

## Blockers / Missing Tools

- `docker` is not installed on the host. Containerized workflows cannot run until Docker is installed, though local Python, SQLite, and PostgreSQL development is unblocked.
