# House finder (house, house-admin, penispals): AGENT.md

> Read this first. It's the human-curated fact sheet for this project on TNV-server. Keep it true: fix any fact you find wrong.
> Learned memory lives in OpenWolf's `.wolf/` (`.wolf/cerebrum.md` = decisions and preferences, `.wolf/STATUS.md` = session handoff, `.wolf/buglog.json` = bugs; AGENT.md holds the facts, .wolf holds what agents learned). Server-wide: `~/AGENT.md` (index of every project), `~/.claude/CLAUDE.md`, and infra notes (`read_note("apps/house-finder")` with the tnv-server MCP tools, or `~/infra/notes/apps/house-finder.md`).
> **Before you finish a session, update "Current state / where we left off" at the bottom** (date, what changed, what's next).

## Purpose

Self-hosted house-share finder for a group of friends: scrapes UK listing sites, works out real cost per person per week, scores places and emails digests. Multi-site: house.tamairnv.co.uk (original), penispals.tamairnv.co.uk, admin at house-admin.tamairnv.co.uk. Its container also hosts the `house` Cloudflare tunnel connector (house-finder-tunnel). Read PLAN.md and its own CLAUDE.md notes too.

## Where it lives

| | |
|---|---|
| URL | https://house.tamairnv.co.uk, https://house-admin.tamairnv.co.uk, https://penispals.tamairnv.co.uk |
| Login | Cloudflare Access on every site (panel cards house and penispals; house-admin is its own Access app, not on the panel). App verifies the JWT (HF_CF_TEAM_DOMAIN, HF_CF_ACCESS_AUD) |
| Folder | `~/house-finder` |
| Repo | TamairNV/house-finder. Server can pull/push only via deploy key ~/.ssh/house_finder_deploy (alias github-house-finder); local main is ahead of GitHub, don't reset it to origin/main |
| Branch state | `main`, 3 commits ahead of origin and a few uncommitted files on 2026-11-08 |

## Run, deploy, roll back

- Deploy: `cd ~/house-finder && docker compose up -d --build` (docker-compose.yml only; the .claude and .playwright files are overlays).
- Tests: mount tests into the image with PYTHONPATH=/app and pytest + respx, or `smoke-test --tests`. Use `--tb=line`: tracebacks can print .env values.
- The server has no gh CLI: open PRs from the GitHub page or the Mac.
- Back up first: `tar czf ~/backups/house-finder_$(date +%Y%m%d-%H%M%S).tgz -C /home/tnv house-finder` (plus a copy of `.env`). For a Docker app also tag the running image: `docker tag <image> <image>:rollback-<date>`, then roll back by re-tagging it and `docker compose up -d --no-build`, or by restoring the tarball.

## Ports and binds

- 127.0.0.1:8095 -> 8000 (all three sites share it; tunnel `house` routes by hostname).

## Containers and processes

- `house-finder` (FastAPI app, scheduler, scraper).
- `house-finder-tunnel`: plain `docker run` cloudflared on the host network, runs tunnel `house` for most *.tamairnv.co.uk hostnames. Not part of the compose file; config in ~/house-finder-tunnel/tunnel.env.

## Data

- `data/house_finder.db` (original site), `data/sites/<slug>/house_finder.db` per extra site, `data/admin.db` (admin, also tunnel config backups), `data/logs/app.log`. backup-before-*.db files are pre-migration copies.
- `config.yaml` is only read on first start; settings live in the DB after that.

## Secrets (names only, never values)

- `.env`: HF_BASE_URL, HF_UI_USERNAME, HF_UI_PASSWORD, HF_SMTP_HOST, HF_SMTP_PORT, HF_SMTP_STARTTLS, HF_SMTP_USERNAME, HF_SMTP_FROM, HF_REQUEST_DELAY_SECONDS, HF_DUMP_HTML, HF_PLAYWRIGHT_ENABLED, HF_SCHEDULER_ENABLED, HF_ADMIN_EMAILS, HF_CF_API_TOKEN, HF_CF_TEAM_DOMAIN, HF_CF_ACCESS_AUD, HF_ACCESS_MANAGED_BY_PANEL, HF_ADMIN_HOST, KEYS_APP_TOKEN, HF_PANEL_MANAGED_SITES.
- From the vault at startup (keys_run.py): HF_CF_API_TOKEN, HF_ORS_API_KEY, HF_SMTP_PASSWORD, CLAUDE_CODE_OAUTH_TOKEN.
- HF_CF_API_TOKEN keeps a copy in .env because ~/infra/collector reads it: rolling it means updating that copy too. It's the Cloudflare token everything uses.

## Depends on

- keys (keys-net).
- access-panel owns the login lists (HF_ACCESS_MANAGED_BY_PANEL, HF_PANEL_MANAGED_SITES).
- Every site on tunnel `house` depends on house-finder-tunnel.

## Health check

- `curl -s localhost:8095/healthz` (only /healthz and /static are open without a token).
- Smoke-test sites: `house`, `house-admin`, `penispals` (plus `tests house-finder`).
- After any change run `smoke-test` (and `smoke-test --tests` if you touched access-panel or house-finder). Don't finish with a new FAIL.

## Gotchas

- HF_DEFAULT_SITE_STRICT_AUTH defaults to true: requests without a valid Access token get 403, including LAN and localhost.
- house-finder-tunnel ERR lines are almost all 'stream canceled by remote' on share.* video range requests: harmless.
- New sites from 'New site' don't get a panel card; deleting a panel-managed site removes its Access app but leaves the panel card.
- test_api_roundtrip reads real SMTP settings from .env.

## Current state / where we left off

Agents: add a dated line here at the end of every session, newest last, and trim old lines once they stop mattering.

- 2026-11-08: AGENT.md created from the code, compose files and infra notes (server map work).
