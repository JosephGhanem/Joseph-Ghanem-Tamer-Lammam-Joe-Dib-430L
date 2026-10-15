# Security Incident Detection and Response Management System

EECE 435L Software Tools Lab — Sprint 1

Team: Joseph Ghanem, Tamer Lammam, Joe Dib.

## Current status

Initial learning scaffold only. No service endpoints, database tables, or application tests are implemented. The official assignment has been read; requirements and unresolved design decisions are recorded in `docs/requirements.md`. The repository name intentionally follows the requested `430L` spelling.

## Local environment

A Python 3.13 virtual environment has been created in `.venv`.

```sh
source .venv/bin/activate
python --version
# After reviewing the proposed dependencies:
python -m pip install -r requirements.txt
cp .env.example .env
```

Dependencies have not yet been installed. Set local secrets in `.env`; never commit it. PostgreSQL client tools are installed, but the default local connection did not respond during inspection. Database setup remains pending.

## Layout

- `services/`: nine assignment-named independent FastAPI service placeholders.
- `shared/`: shared conventions and narrowly scoped utilities, pending design review.
- `tests/`: future behavioral and integration tests.
- `docs/`: requirements, architecture, contributions, and verification records.

## Team workflow

Use `main`, `joseph-services`, `tamer-services`, and `joe-services`. Joseph works on `joseph-services`. Teammates own their respective branches. Submit small pull requests to `main`, request teammate review, resolve conflicts together, and never force-push or commit secrets. See `docs/team-workflow.md` for team steps and the GitHub plan limitation that prevents enforcing branch protection on this private repository.

Milestones require showing changes, running available checks, and asking Joseph to review before committing and pushing. See the actual local and remote Git history for completed milestones.
