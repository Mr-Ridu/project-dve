# Handover — DVE / Techno Mate website

_Last updated: 28 November 2026._

## Repo

- Project: `D:\Coding Projects\Frontend projects\Machinery custom\Xstrahl Clone` (Django, Tailwind)
- Remote: `https://github.com/Mr-Ridu/project-dve.git`, branch `main`
- Working tree clean; everything below is committed and pushed.
- Recent history: `092dc81` open registration (no staff approval), `1d1a801` YouTube poster fallback for thumbnails, `9713d51` staff sign-in lands on the dashboard, `4d31f22` footer policy links, `ed79d57` home band filtered to the Presentation category, `22be0e7` Bunny Stream removed.

## Live server

- Live URL: `https://dve.growingitagency.com/` — **current**; the November 2026 changes (YouTube-only playback, presentation band, thumbnails, dashboard redirect, open registration + migration `accounts.0004`) are deployed.
- cPanel paths: app `/home/growingi/dve-file`, docroot `/home/growingi/dve.growingitagency.com/` (`static/`, `media/`), restart file `dve-file/tmp/restart.txt`.
- Deploy: SFTP (`growingi@growingitagency.com`, key `tmp/ssh/tmt_deploy`, `BatchMode=yes`, `UserKnownHostsFile=tmp/ssh/known_hosts.deploy`), upload the changed files, then touch `tmp/restart.txt`. There is no shell, so migrations are run by downloading `db.sqlite3`, running `migrate` on a local copy, and uploading it back (`DJANGO_DB_PATH=<copy> manage.py migrate`).
- Live superuser: `dveadmin` (the existing password should be rotated — it has been shared in chat).
- Never overwrite the live `.env`; back up `db.sqlite3` before any deliberate DB replacement.

## Local dev

- `http://127.0.0.1:8791/` — `runserver --noreload`, listener PID **18120** (stop with `powershell Stop-Process -Id 18120 -Force`; plain `kill` does not work on Windows).
- Checks: `"D:/Coding Applications/Python/python.exe" manage.py test accounts core tutorials dashboard` → **205 tests**, `manage.py makemigrations --check` → no changes, `npm run build:css` for Tailwind.

## Access model (changed 28 November 2026)

- Registration is **open**: a new account is created `approval_status = approved`, so a visitor can register, sign in and watch every published tutorial with **no staff approval and no per-tutorial grant**.
- `approval_status` remains as a lock: setting an account to **Pending** or **Rejected** denies the next request; **Approve** restores access. Staff can not approve themselves.
- The single predicate is `tutorials/access.py::can_access` — authenticated + active + approved + tutorial published. With `TUTORIALS_REQUIRE_GRANTS=1` the strict clause (`access_all_tutorials` or a `TutorialAccess` row) comes back; the dashboard grant tools work in either mode.
- Consequence to keep in mind: there is now **no gate on sign-ups** other than a rate limiter. See "Open risks" below.

## Video

- Providers: **YouTube** (unlisted, privacy-enhanced embed) and **Plain URL** (self-hosted file, unsigned — dev/preview only). Bunny Stream is gone; its guide is kept with a superseded banner.
- Thumbnails: an uploaded image wins, otherwise `Tutorial.thumbnail_url` falls back to `https://i.ytimg.com/vi/<id>/hqdefault.jpg`. `/media/tutorial_thumbs/` is web-mapped on the host.

## Open risks / follow-ups

- **Spam sign-ups.** `/accounts/register/` has no CAPTCHA, no email verification and — as built — no effective rate limit: the throttle key is `(scope, ip, username)` and the register view never records a failure, so every submission is a fresh attempt. A bot can create accounts in bulk; each one only unlocks the same public videos, so the damage is DB bloat, junk emails and inflated view counts rather than data exposure. Cheap fixes: a per-IP registration counter, a honeypot field, or an admin `REGISTRATION_OPEN` switch.
- Rotate the `dveadmin` password.
- Paid/private material still needs real video protection (Cloudflare R2 + signed URLs or Stream); Plain URL hands the file link to the browser.

## Waiting on the client

See `docs/ক্লায়েন্ট-শর্ট-ফর্ম.md` (short Bengali form) and `docs/CLIENT_CONTENT_FORM.md` (full version, backup only).

Blocking items: real user-spotlight quote, Presentation video, sector order, product descriptions (brief has `AAAA…` placeholders), events dates, form emails, extra social URLs, E-Tender scope.

## Next actions

1. Rotate the live `dveadmin` password and store it somewhere private.
2. Decide whether open registration stays as-is or gets the anti-spam guard above.
3. Fill in whatever the client returns; defaults are already defined in the short form.
