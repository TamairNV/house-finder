"""Environment-level settings (secrets, paths). User-editable search settings live in profile.py."""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_prefix="HF_", extra="ignore")

    data_dir: Path = Path("data")
    database_url: str | None = None  # default: sqlite in data_dir
    config_file: Path = Path("config.yaml")  # optional seed for the profile
    base_url: str = "http://localhost:8000"  # used for links in emails
    timezone: str = "Europe/London"

    # Optional HTTP basic auth for the web UI (recommended if exposed beyond LAN)
    ui_username: str | None = None
    ui_password: str | None = None

    # SMTP (e.g. Gmail with an app password: smtp.gmail.com:587, starttls)
    smtp_host: str | None = None
    smtp_port: int = 587
    smtp_username: str | None = None
    smtp_password: str | None = None
    smtp_from: str | None = None
    smtp_starttls: bool = True
    smtp_ssl: bool = False

    # Optional routing APIs for real commute times (fallback: distance-based estimate)
    ors_api_key: str | None = None  # openrouteservice.org, free tier
    google_maps_api_key: str | None = None  # Routes API, for public transport times

    # AI overview / Q&A on listings.
    #   auto: Claude API if a key is set, else the Claude Code CLI if it's installed (uses your Claude
    #   subscription), else off (AI buttons hidden).
    ai_provider: str = "auto"  # auto | api | claude_cli | off
    anthropic_api_key: str | None = None  # falls back to ANTHROPIC_API_KEY
    ai_model: str = "claude-opus-5-5"  # API only
    ai_effort: str = "medium"  # API only: low | medium | high
    claude_cmd: str = "claude"  # Claude Code CLI binary
    claude_model: str | None = None  # CLI only, e.g. "opus" or "sonnet"; default = your Claude Code default
    claude_timeout: int = 240

    # Login allow-list (Cloudflare Access) managed from Settings. Token needs Access: Apps and Policies: Edit.
    cf_api_token: str | None = None
    cf_account_id: str | None = None  # found automatically when the token sees one account
    cf_access_app_id: str | None = None  # found from base_url's hostname
    cf_access_policy_id: str | None = None  # first Allow policy on that app
    admin_emails: str = ""  # comma separated; only these can edit the list (empty = anyone signed in)
    access_managed_by_panel: bool = False  # admin.tamairnv.co.uk owns the list, so the editor here turns off
    panel_managed_sites: str = ""  # comma separated slugs of other sites whose list admin.tamairnv.co.uk owns
    default_site_strict_auth: bool = True  # the original site also needs a valid Access login; no LAN way in
    cf_team_domain: str | None = None  # e.g. team.cloudflareaccess.com; verifies the Access login token
    cf_access_aud: str | None = None  # the house Access app's AUD; no AUD means nobody counts as signed in

    # Several sites in one app (see tenancy.py). The admin site lists them and sets new ones up.
    default_site_slug: str = "house"  # the original site (HF_BASE_URL's host, data/house_finder.db)
    admin_host: str = "house-admin.tamairnv.co.uk"
    admin_database_url: str | None = None  # default: sqlite data/admin.db
    admin_access_aud: str | None = None  # the admin site's Access AUD (the setup command stores it in admin.db too)
    admin_access_policy: str = "Tamair only"  # reusable Access policy for the admin site (made if missing)
    site_domain: str = "tamairnv.co.uk"  # new sites get <slug>.<site_domain>
    cf_zone_id: str | None = None  # found from site_domain when empty
    cf_tunnel_id: str | None = "1b7d6f75-aeea-4d8a-9026-1266a79e8e28"  # tunnel "house" on TNV-server
    tunnel_service: str = "http://localhost:8095"  # where the tunnel sends new hostnames
    access_session: str = "720h"
    log_requests: bool = True  # request log for the admin network page

    # Scraping
    scheduler_enabled: bool = True
    user_agent: str = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 14_5) AppleWebKit/537.36 "
                       "(KHTML, like Gecko) Chrome/129.0 Safari/537.36")
    request_delay_seconds: float = 4.0  # polite delay between requests to the same site
    dump_html: bool = False  # save raw pages to data/dumps for parser debugging
    playwright_enabled: bool = False  # use a headless browser for JS-heavy sites
    cache_photos: bool = True

    @property
    def db_url(self) -> str:
        return self.database_url or f"sqlite:///{(self.data_dir / 'house_finder.db').as_posix()}"

    @property
    def ai_key(self) -> str | None:
        import os
        return self.anthropic_api_key or os.environ.get("ANTHROPIC_API_KEY")

    @property
    def admins(self) -> set[str]:
        return {e.strip().lower() for e in self.admin_emails.split(",") if e.strip()}

    @property
    def smtp_configured(self) -> bool:
        return bool(self.smtp_host and self.smtp_from)


@lru_cache
def get_settings() -> Settings:
    s = Settings()
    s.data_dir.mkdir(parents=True, exist_ok=True)
    return s
