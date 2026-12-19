# SnappyMail tester-env deployment (SMA)

Reproducible source-built environment for SnappyMail (`the-djmaze/snappymail`),
used by the RL training corpus for deterministic UI testing scenarios.

## Baseline and Provenance

| Field | Value |
| --- | --- |
| Upstream repo | `https://github.com/the-djmaze/snappymail` |
| Upstream release tag | `v3.3.3.1` (tag object `41273ba5aba5ccf33555a2fbe1445fd5deb00caf`, tagged 2026-12-17) |
| Upstream commit SHA | `4ac4698a7d8e5ad5dc49db7a60da9c9f628e8baa` |
| Canonical fork | `https://github.com/sma-rl-dev/snappymail` |
| Fork branch | `tester-env-baseline` |

All tester-env tooling lives at the fork root:
- `tester-env` (CLI entrypoint)
- `docker-compose.tester-env.yml` (compose stack)
- `tester-env-seed.json` (static seed manifest)
- `tester-env-content/` (`init-snappymail.sh`, `configure-snappymail.php`, `seed_data.py`, `seed.py`, `verify.py`, `mailserver/`)
- `DEPLOY-SMA.md` (this file)

## Quick Start

```bash
./tester-env deploy   # Build from editable source, start snappymail + mailserver, wait for HTTP 200
./tester-env seed     # Populate deterministic IMAP folders/messages, identities, prefs, SQLite contacts, Sieve
./tester-env verify   # Verify web/admin UI, domain config, identities, mailboxes, contacts, and Sieve rules
./tester-env reset    # Run docker compose down -v --remove-orphans (removes containers + volumes; keeps image)
./tester-env stop     # Stop containers while preserving volumes
./tester-env status   # Show compose state, HTTP status, URLs, credentials, and image tag
./tester-env logs     # Tail container logs (optional service: snappymail | mailserver)
```

Options & environment variables:
- `--port PORT` / `PORT` (default `8270`)
- `--run-id ID` / `RUN_ID` (scopes compose project, containers, and volumes; never baked into `IMAGE_TAG`)
- `--project-name NAME` / `COMPOSE_PROJECT_NAME`
- `IMAGE_TAG` (default `tester-env-snappymail:dev`)
- `TESTER_ENV_BROWSER_ORIGIN` (default `http://localhost:${PORT}`)
- `SNAPPYMAIL_ADMIN_PASSWORD` (default `SnappyAdmin123!`)

## URLs and Deterministic Credentials

- Webmail URL (host): `http://localhost:8270/`
- Webmail URL (browser container): `http://host.docker.internal:8270/`
- Admin panel URL: `http://localhost:8270/?admin` (`http://host.docker.internal:8270/?admin`)

| Role | Login | Password | Notes |
| --- | --- | --- | --- |
| Primary user | `alice@example.com` | `AlicePass123!` | Default domain `example.com`; 2 identities |
| Secondary user | `bob@example.com` | `BobPass123!` | 1 identity |
| Admin panel | `admin` | `SnappyAdmin123!` | `/?admin`; deterministic `password_hash()`, `weakPassword=false` |

## Build and Service Topology

Defined in `docker-compose.tester-env.yml`:

1. `snappymail`: Built from editable source via `.docker/release/Dockerfile` (`alpine:3.24.4` builder running `yarn install` + `php cli/release.php --phar`, runtime `php:8.5-fpm-alpine` + `nginx` + `supervisor`). Entrypoint wrapper `tester-env-content/init-snappymail.sh` runs `tester-env-content/configure-snappymail.php` to set `SECURE_COOKIES=false`, deterministic admin password hash (removing `admin_password.txt`), SQLite contacts (`contacts.type=sqlite`), `default_domain=example.com`, and `example.com` domain JSON pointing at `mailserver` (IMAP `143`, SMTP `587`, ManageSieve `4190`).
2. `mailserver`: Built from `tester-env-content/mailserver/Dockerfile` (`tester-env-snappymail-mailserver:dev`), lightweight Alpine Dovecot (IMAP 143, ManageSieve 4190, LMTP) + Postfix (SMTP 25/587) for `example.com` (`alice@example.com` and `bob@example.com`).

## Seeded Data (Northstar Labs / `example.com`)

Populated by `./tester-env seed` (`tester-env-content/seed.py` + `seed_data.py`, fixed UTC dates `2026-09-18`..`2026-10-28`):

- **`alice@example.com`**:
  - **Identities (2)**: Primary `Alice Vance` (`exists=true`, preventing first-login Edit Identity blocking modal) and secondary `Alice Vance (Release Ops)` (`id="alice-releases"`, label `Release Engineering`).
  - **Settings**: `MessagesPerPage=20`, `UseThreads=true`, `ContactsAutosave=false`.
  - **IMAP folders (8) & messages (20)**:
    - `INBOX` (8 messages: 3 unread including flagged `Q4 Checkout API Latency Review`, `Design Review: Updated Billing Banner`, `Staging PostgreSQL Backup Verification`; 5 read including flagged `Re: Q4 Launch Plan & Milestone Sign-off`, `Q4 Launch Plan & Milestone Sign-off`, `October Cloud Hosting Statement - INV-2026-104`, `Regression Suite Results for Build 3.3.2`, `Quarterly SSH Key Rotation Reminder for Staging Deploy Hosts`).
    - `Sent` (3 messages, including middle reply in the 3-message `Q4 Launch Plan & Milestone Sign-off` thread).
    - `Drafts` (2 editable `\Draft` messages: `Draft: November On-Call Handoff Notes`, `Draft: Load Test Plan for Checkout API`).
    - `Archive` (2 messages), `Trash` (1 message), `Junk` (0 messages).
    - `Projects` (2 messages, 1 unread), `Invoices` (2 messages).
  - **SQLite contacts (7)**: Bob Rivera, Clara Chen, Devon Patel, Elena Brooks, Hannah Lind, Marcus Webb, Priya Nair.
  - **Sieve filters (3, active script `rainloop.user`)**: enabled `Route Cloud Hosting Invoices`, enabled `File Project Atlas Updates`, disabled `Auto-archive Digest Alerts`.
- **`bob@example.com`**:
  - **Identities (1)**: `Bob Rivera` (`exists=true`).
  - **IMAP folders (6) & messages (5)**: `INBOX` (3 messages, 1 unread, 1 flagged), `Sent` (1), `Drafts` (1), `Archive` (0), `Trash` (0), `Junk` (0).
  - **SQLite contacts (2)**: Alice Vance, Elena Brooks.

See `tester-env-seed.json` (`schema_version: 1`) for the 8 structured requirement entries.

## Reset and Idempotence

- `./tester-env reset` executes `docker compose down -v --remove-orphans`, removing containers and named volumes (`snappymail_data`, `mail_data`) while preserving `IMAGE_TAG`.
- `./tester-env seed` clears seeded IMAP folders and contacts before populating, making repeated seed invocations idempotent.
- Verified across 2+ clean `reset -> deploy -> seed -> verify` cycles and idempotent re-seed.

## Browser Verification Evidence

Verified in Chromium against `http://host.docker.internal:8270/` and `http://host.docker.internal:8270/?admin`:
- Smoke check: logged in as `alice@example.com` / `AlicePass123!`, composed and sent email to `bob@example.com`, confirmed persistence across page reload, confirmed delivery in Bob's inbox, and verified admin panel login (`admin` / `SnappyAdmin123!`).
- Seed check: visually confirmed all 7 seeded UI areas in Chromium (Inbox unread/flagged/threaded messages, custom folders, Drafts, Sent/Archive/Trash, SQLite contacts, identities/preferences without Edit Identity blocking modal, Sieve filters, and `/?admin` domain configuration).
