# Arbox WOD cloud helper

Runs in GitHub Actions (not on your computer). Twice a day it logs in to
Arbox with credentials stored as GitHub repository secrets, fetches the
workout content for today and tomorrow, and commits it to `wod.json`.
Muse reads that file on its own — no ongoing action needed from you.

## One-time setup (~3 minutes)

1. Create a new GitHub repository (any name, e.g. `arbox-wod`).
   Make it **public** so Muse can read `wod.json` without extra credentials —
   the file contains only the box's workout content. Your email and password
   stay in GitHub's encrypted secrets and are never exposed, even in a
   public repo.
2. Upload the files from this folder to it, keeping the structure:
   - `fetch_wod.py`
   - `.github/workflows/fetch-wod.yml`
3. In the repo: **Settings → Secrets and variables → Actions → New repository secret**
   - `ARBOX_EMAIL` = your Arbox login email
   - `ARBOX_PASSWORD` = your Arbox password
4. Go to the **Actions** tab, enable workflows if asked, open
   **Fetch Arbox WOD** and click **Run workflow** once to test.
5. Tell Muse the repository name. Muse will read `wod.json` from then on.

The password lives only in GitHub's encrypted secrets store. It is never
printed, logged, or committed. `wod.json` contains workout content only.
