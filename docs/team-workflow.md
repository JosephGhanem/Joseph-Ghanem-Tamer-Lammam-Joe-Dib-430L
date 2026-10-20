# Team GitHub workflow

Repository: https://github.com/JosephGhanem/Joseph-Ghanem-Tamer-Lammam-Joe-Dib-430L

Visibility verified private; default branch is `main`.

| Student | GitHub | Working branch | Services |
| --- | --- | --- | --- |
| Joseph Ghanem | JosephGhanem | joseph-services | Users, Assets, Incidents |
| Tamer Lammam | Tamlam10 | tamer-services | Threat Intelligence, Audit Logging, Security Reports |
| Joe Dib | Djoe2490 | joe-services | Vulnerabilities, Notifications, Playbooks |

The original invitations were followed by actual teammate commits. The current common report and docs/evidence/sprint1/github/history.json preserve verified GitHub attribution for JosephGhanem, Tamlam10 and Djoe2490. Integration/report work is committed by the configured Joseph account; no teammate identity is impersonated.

## Contributing

Each teammate clones the repository, selects their own branch, and commits and pushes their own work. Do not share credentials or author commits in a teammate's name.

```sh
git clone https://github.com/JosephGhanem/Joseph-Ghanem-Tamer-Lammam-Joe-Dib-430L.git
cd Joseph-Ghanem-Tamer-Lammam-Joe-Dib-430L
git switch tamer-services # Joe uses joe-services; Joseph uses joseph-services.
git fetch origin
git merge origin/main
```

Before committing, inspect `git diff` and run checks appropriate to the change. Add only intended files, use a meaningful commit message, and push the personal branch. Open a pull request targeting `main`, describe the requirement and actual verification, and request another team member's review. Resolve feedback before merging. Fetch and merge the updated `origin/main` into personal branches before subsequent work. Never force-push, overwrite another member's branch, or commit `.env` or credentials.

## Enforcement limitation

GitHub rejected main branch protection with HTTP 403: this private repository requires GitHub Pro (or a visibility change) for that feature. The repository remains private as requested. One approving review, blocked force pushes, and blocked deletion were requested but are not enforced. Follow the review workflow manually unless the account later enables protection. No subscription or visibility change was made.

## Verified initial milestone

Initial scaffold commit: `ba7efa5`. All four branches were pushed. Checks verified nine service directories, readable Markdown, ignored secrets and virtual environment, and a clean staged diff. No application tests exist; no API, database, or Postman execution is claimed.

## Current common milestone

The current backend has all nine services, 147 tests plus 10 subtests, 68 live integration checks, 187 actual Postman UI cases, and a common Word report. The initial scaffold verification below is historical. The main branch is the shared deliverable after integration; personal branches remain available for subsequent sprint work.
