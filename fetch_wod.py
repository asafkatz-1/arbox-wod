#!/usr/bin/env python3
"""Fetch Arbox WOD content for today and the next 13 days (Asia/Jerusalem),
i.e. everything the box has published (Asaf asked 2026-12-17 to always
fetch all available days, not just today+tomorrow).

Runs in GitHub Actions. Credentials come from repository secrets
(ARBOX_EMAIL, ARBOX_PASSWORD) and are never printed or written to disk.
Output: wod.json with only the workout sections per date (section,
category and type names plus the workout text). The raw API response is
never written out, so nothing personal can end up in the public repo.
"""
import json
import os
import sys
import urllib.request
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

BASE = "https://apiappv2.arboxapp.com/api/v2"
HEADERS = {
    "Content-Type": "application/json",
    "whitelabel": "Arbox",
    "version": "15",
    "referername": "app",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
}


def post(path, body, extra_headers=None):
    headers = dict(HEADERS)
    if extra_headers:
        headers.update(extra_headers)
    req = urllib.request.Request(
        f"{BASE}/{path}",
        data=json.dumps(body).encode(),
        headers=headers,
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode())


def extract_sections(node, ctx=None, found=None):
    """Collect workout sections from the logbook response, whatever its
    exact nesting: any dict with a non-empty 'comment' is a section, and
    section/category/type labels come from the named fields around it.
    Everything else in the response is dropped."""
    ctx = ctx or {}
    found = [] if found is None else found
    if isinstance(node, dict):
        ctx = dict(ctx)
        for key, label in (("box_sections", "section"),
                           ("box_categories", "category"),
                           ("workout_type", "type")):
            value = node.get(key)
            if isinstance(value, dict) and value.get("name"):
                ctx[label] = value["name"]
            elif isinstance(value, str) and value:
                ctx[label] = value
        comment = node.get("comment")
        if isinstance(comment, str) and comment.strip():
            entry = dict(ctx)
            if node.get("title"):
                entry["title"] = node["title"]
            entry["comment"] = comment
            if entry not in found:
                found.append(entry)
        for value in node.values():
            extract_sections(value, ctx, found)
    elif isinstance(node, list):
        for item in node:
            extract_sections(item, ctx, found)
    return found


def main():
    email = os.environ["ARBOX_EMAIL"]
    password = os.environ["ARBOX_PASSWORD"]

    login = post("user/login", {"email": email, "password": password})
    data = login.get("data") or {}
    token = data.get("token")
    refresh = data.get("refreshToken")
    if not token:
        print("Login failed: no token in response", file=sys.stderr)
        return 1

    auth = {"accesstoken": token, "refreshtoken": refresh or ""}
    today = datetime.now(ZoneInfo("Asia/Jerusalem")).date()
    out = {"fetched_at": datetime.now(ZoneInfo("Asia/Jerusalem")).isoformat(), "days": {}}
    for offset in range(14):
        day = today + timedelta(days=offset)
        result = post("logbook/workouts", {"date": day.isoformat()}, auth)
        out["days"][day.isoformat()] = extract_sections(result.get("data"))

    with open("wod.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print("Wrote wod.json for", ", ".join(out["days"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
