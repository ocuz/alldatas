#!/usr/bin/env python3
import requests, time, sys, os, json

INFILE = "uids.txt"
LOG = "logs.txt"
BAD = "inexistant.txt"
API = "https://users.roblox.com/v1/users/{}"
HEADERS = {"User-Agent":"rbx-user-fetch/1.0"}

def sanitize(val):
    if val is None:
        return ""
    s = str(val)
    s = s.replace("\r\n", "\\n").replace("\n", "\\n").replace("\r", "\\n")
    s = s.replace(";", ",")
    s = s.replace('"', '""')
    return f'"{s}"'

if not os.path.exists(INFILE):
    print(f"{INFILE} not found", file=sys.stderr); sys.exit(1)

uids = [line.strip() for line in open(INFILE, "r", encoding="utf-8") if line.strip()]

session = requests.Session()
session.headers.update(HEADERS)

i = 0
while i < len(uids):
    uid = uids[i]
    try:
        r = session.get(API.format(uid), timeout=10)
    except Exception as e:
        print(f"ERROR network for {uid}: {e}", file=sys.stderr)
        i += 1
        continue

    if r.status_code == 429:
        time.sleep(5)
        continue

    try:
        data = r.json()
    except Exception:
        print(f"ERROR parsing JSON for {uid}: HTTP {r.status_code}", file=sys.stderr)
        i += 1
        continue

    if isinstance(data, dict) and data.get("errors"):
        errs = data["errors"]
        if any(e.get("code") == 3 for e in errs):
            with open(BAD, "a", encoding="utf-8") as f:
                f.write(uid + "\n")
            i += 1
            continue

    if r.status_code != 200:
        print(f"HTTP {r.status_code} for {uid}: {data}", file=sys.stderr)
        i += 1
        continue

    created = data.get("created", "")
    description = data.get("description", "")
    displayName = data.get("displayName", "")
    externalAppDisplayName = data.get("externalAppDisplayName", "")
    hasVerifiedBadge = data.get("hasVerifiedBadge", "")
    _id = data.get("id", "")
    isBanned = data.get("isBanned", "")
    name = data.get("name", "")

    fields = [
        created,
        description,
        displayName,
        externalAppDisplayName,
        hasVerifiedBadge,
        _id,
        isBanned,
        name
    ]
    line = ";".join(sanitize(f) for f in fields)

    with open(LOG, "a", encoding="utf-8") as f:
        f.write(line + "\n")
        f.flush()
    print(line)

    i += 1
