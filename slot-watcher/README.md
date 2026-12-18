# VFS slot watcher (alert only)

## Setup (about 10 minutes)
1. **Phone alerts**: install the free "ntfy" app, tap +, subscribe to a topic with a
   long random name (e.g. `accra-mvv-k39dj29xq`). Anyone who knows the name can
   send/read it, so make it hard to guess.
2. **GitHub**: create a free account, make a new repository, upload all files from
   this folder (keep the `.github/workflows/check.yml` path).
   - Public repo = unlimited free runs (logs are public, but secrets are hidden and
     this script prints nothing sensitive).
   - Private repo = only ~2000 free minutes/month, so change the cron in check.yml
     to `*/30 * * * *`.
3. **Secrets**: Repo -> Settings -> Secrets and variables -> Actions -> New secret:
   - `START_URL` = the VFS page where you begin scheduling (open the Dutch Accra
     appointment link fresh, not an old session link from mid-flow).
   - `NTFY_TOPIC` = your topic name from step 1.
4. **Test**: Actions tab -> "Check VFS slots" -> Run workflow. Green with "No slots."
   in the log = working. A red run = blocked or the page differs; download the
   screenshot from the run summary.

## Notes
- Alert only; it never books anything.
- GitHub pauses scheduled runs on repos with no activity for 60 days; re-enable if so.
- A failed (red) run means VFS blocked it or the page changed. GitHub emails you on failures.
- VFS may prohibit automated access in its terms; use at your own risk and keep the interval long.
