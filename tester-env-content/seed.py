#!/usr/bin/env python3
"""Deterministic seeder for SnappyMail (IMAP mailboxes, identities, settings, SQLite contacts, Sieve)."""
from __future__ import annotations

import argparse
import base64
import datetime as dt
import email.utils
import http.cookiejar
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request

from seed_data import (
    CONTACTS,
    IDENTITIES,
    MAILBOX_MESSAGES,
    SIEVE_FILTERS_ALICE,
    USER_FOLDERS,
    USER_SETTINGS,
    USERS,
)

IMAP_REMOTE_SCRIPT = r"""
import datetime as dt
import email.message
import email.utils
import imaplib
import json
import sys

MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")

def format_internaldate(date_str: str) -> str:
    parsed = dt.datetime.strptime(date_str, "%Y-%m-%d %H:%M:%S").replace(tzinfo=dt.timezone.utc)
    return f'"{parsed.day:02d}-{MONTHS[parsed.month - 1]}-{parsed.year:04d} {parsed.hour:02d}:{parsed.minute:02d}:{parsed.second:02d} +0000"'

def format_rfc2822(date_str: str) -> str:
    parsed = dt.datetime.strptime(date_str, "%Y-%m-%d %H:%M:%S").replace(tzinfo=dt.timezone.utc)
    return email.utils.format_datetime(parsed, usegmt=True)

def build_rfc822(msg_spec: dict) -> bytes:
    msg = email.message.EmailMessage()
    msg["From"] = msg_spec["from"]
    msg["To"] = msg_spec["to"]
    if msg_spec.get("cc"):
        msg["Cc"] = msg_spec["cc"]
    msg["Subject"] = msg_spec["subject"]
    msg["Date"] = format_rfc2822(msg_spec["date"])
    msg["Message-ID"] = msg_spec["id"]
    if msg_spec.get("in_reply_to"):
        msg["In-Reply-To"] = msg_spec["in_reply_to"]
    if msg_spec.get("references"):
        msg["References"] = msg_spec["references"]
    msg.set_content(msg_spec["body"])
    return msg.as_bytes()

payload = json.load(sys.stdin)
users = payload["users"]
folders_by_user = payload["folders"]
messages_by_user = payload["messages"]

for email_addr, password in users.items():
    imap = imaplib.IMAP4("127.0.0.1", 143)
    typ, _ = imap.login(email_addr, password)
    if typ != "OK":
        raise RuntimeError(f"IMAP login failed for {email_addr}")

    for folder in folders_by_user[email_addr]:
        if folder != "INBOX":
            imap.create(folder)
        imap.subscribe(folder)

        typ, _ = imap.select(folder, readonly=False)
        if typ != "OK":
            raise RuntimeError(f"IMAP SELECT {folder} failed for {email_addr}")
        typ, data = imap.search(None, "ALL")
        if typ == "OK" and data and data[0].strip():
            imap.store("1:*", "+FLAGS", "(\\Deleted)")
            imap.expunge()

    for folder, msgs in messages_by_user.get(email_addr, {}).items():
        for msg_spec in msgs:
            raw = build_rfc822(msg_spec)
            flags = " ".join(msg_spec.get("flags", ()))
            flag_str = f"({flags})" if flags else "()"
            internal_date = format_internaldate(msg_spec["date"])
            typ, resp = imap.append(folder, flag_str, internal_date, raw)
            if typ != "OK":
                raise RuntimeError(f"IMAP APPEND to {folder} failed for {email_addr}: {resp}")

    imap.logout()
print("imap-seed: OK")
"""


def make_opener() -> urllib.request.OpenerDirector:
    jar = http.cookiejar.CookieJar()
    return urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))


def fetch_text(opener: urllib.request.OpenerDirector, url: str) -> tuple[int, str]:
    req = urllib.request.Request(url, method="GET")
    with opener.open(req, timeout=15) as resp:
        return resp.status, resp.read().decode("utf-8", errors="replace")


def post_json(
    opener: urllib.request.OpenerDirector,
    url: str,
    payload: dict,
    token: str,
) -> dict:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        method="POST",
        headers={
            "Content-Type": "application/json",
            "X-SM-Token": token,
        },
    )
    with opener.open(req, timeout=20) as resp:
        body = resp.read().decode("utf-8", errors="replace")
    parsed = json.loads(body)
    if parsed.get("ErrorCode"):
        raise RuntimeError(f"SnappyMail API error on {payload.get('Action')}: {parsed!r}")
    return parsed


def extract_app_data(raw: str) -> dict:
    text = raw.strip()
    if text.startswith("{"):
        return json.loads(text)
    m = re.search(r"window\.__rlAppData\s*=\s*(\{.*\})\s*;", text, re.DOTALL)
    if m:
        return json.loads(m.group(1))
    raise RuntimeError(f"Could not parse AppData payload: {text[:200]!r}")


def build_jcard(user_email: str, spec: dict) -> list:
    slug = re.sub(r"[^a-z0-9]+", "-", spec["email"].lower()).strip("-")
    user_slug = user_email.split("@", 1)[0]
    uid = f"seed-{user_slug}-{slug}"
    return [
        "vcard",
        [
            ["version", {}, "text", "4.0"],
            ["uid", {}, "text", uid],
            ["fn", {}, "text", spec["fn"]],
            ["n", {}, "text", spec["n"]],
            ["email", {"type": "work"}, "text", spec["email"]],
            ["tel", {"type": "work"}, "text", spec["tel"]],
            ["org", {}, "text", spec["org"]],
            ["title", {}, "text", spec["title"]],
            ["note", {}, "text", spec["note"]],
        ],
    ]


def sieve_quote(value: str) -> str:
    escaped = value.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def build_rainloop_sieve_script(filters: list[dict]) -> str:
    eol = "\r\n"
    requires: set[str] = set()
    parts = [
        "# This is SnappyMail sieve script.",
        "# Please don't change anything here.",
        "# RAINLOOP:SIEVE",
        "",
    ]

    for flt in filters:
        raw_json = json.dumps(flt, separators=(",", ":"))
        b64 = base64.b64encode(raw_json.encode("utf-8")).decode("ascii")
        b64_lines = eol.join(b64[i : i + 74] for i in range(0, len(b64), 74))

        cond_lines = []
        for cond in flt["Conditions"]:
            c_type = ":contains" if cond["Type"] == "Contains" else ":is"
            if cond["Field"] == "From":
                cond_lines.append(f'    header {c_type} ["From"] {sieve_quote(cond["Value"])}')
            elif cond["Field"] == "Subject":
                cond_lines.append(f'    header {c_type} ["Subject"] {sieve_quote(cond["Value"])}')

        rule_lines: list[str] = []
        if len(cond_lines) > 1:
            op = "anyof" if flt["ConditionsType"] == "Any" else "allof"
            rule_lines.append(f"if {op}(")
            rule_lines.append(("," + eol).join(cond_lines))
            rule_lines.append(")")
        else:
            rule_lines.append("if " + cond_lines[0].lstrip())
        rule_lines.append("{")
        if flt.get("MarkAsRead"):
            requires.add("imap4flags")
            rule_lines.append('    addflag "\\\\Seen";')
        if flt["ActionType"] == "MoveTo":
            requires.add("fileinto")
            rule_lines.append(f'    fileinto {sieve_quote(flt["ActionValue"])};')
        if flt.get("Stop"):
            rule_lines.append("    stop;")
        rule_lines.append("}")

        enabled = flt.get("Enabled", True)
        parts.extend(
            [
                "/*",
                f"BEGIN:FILTER:{flt['ID']}",
                "BEGIN:HEADER",
                f"{b64_lines}END:HEADER",
                "*/",
                "" if enabled else "/* @Filter is disabled ",
                eol.join(rule_lines),
                "" if enabled else "*/",
                "/* END:FILTER */",
                "",
            ]
        )

    header = ""
    if requires:
        req_list = json.dumps(sorted(requires))
        header = f"require {req_list};{eol}{eol}"
    return header + eol.join(parts)


def seed_imap(
    project_name: str,
    compose_file: str,
    project_dir: str,
) -> None:
    payload = {
        "users": USERS,
        "folders": USER_FOLDERS,
        "messages": MAILBOX_MESSAGES,
    }
    cmd = [
        "docker",
        "compose",
        "-p",
        project_name,
        "-f",
        compose_file,
        "--project-directory",
        project_dir,
        "exec",
        "-T",
        "mailserver",
        "python3",
        "-c",
        IMAP_REMOTE_SCRIPT,
    ]
    res = subprocess.run(
        cmd,
        input=json.dumps(payload),
        text=True,
        capture_output=True,
        check=False,
    )
    if res.returncode != 0:
        raise RuntimeError(
            f"IMAP seed failed (rc={res.returncode}):\nstdout={res.stdout}\nstderr={res.stderr}"
        )


def seed_user_webmail(base_url: str, email_addr: str, password: str) -> None:
    opener = make_opener()
    status, raw = fetch_text(opener, f"{base_url}/?/AppData/")
    if status != 200:
        raise RuntimeError(f"AppData failed: status={status}")
    app_data = extract_app_data(raw)
    token = (app_data.get("System") or {}).get("token") or app_data.get("token") or ""
    if not token:
        raise RuntimeError("Missing CSRF token from AppData")

    login_res = post_json(
        opener,
        f"{base_url}/?/Json/",
        {"Action": "Login", "Email": email_addr, "Password": password},
        token,
    )
    if not login_res.get("Result"):
        raise RuntimeError(f"Login failed for {email_addr}: {login_res!r}")

    status, auth_raw = fetch_text(opener, f"{base_url}/?/AppData/")
    if status != 200:
        raise RuntimeError(f"Authenticated AppData failed for {email_addr}: status={status}")
    auth_data = extract_app_data(auth_raw)
    auth_token = (auth_data.get("System") or {}).get("token") or auth_data.get("token") or token

    # 1. Identities
    ident_ids = []
    for ident in IDENTITIES.get(email_addr, []):
        post_json(
            opener,
            f"{base_url}/?/Json/",
            {"Action": "IdentityUpdate", **ident},
            auth_token,
        )
        ident_ids.append(ident["Id"])
    if ident_ids:
        post_json(
            opener,
            f"{base_url}/?/Json/",
            {"Action": "AccountsAndIdentitiesSortOrder", "Identities": ident_ids},
            auth_token,
        )

    # 2. User preferences
    settings = USER_SETTINGS.get(email_addr)
    if settings:
        post_json(
            opener,
            f"{base_url}/?/Json/",
            {"Action": "SettingsUpdate", **settings},
            auth_token,
        )

    # 3. SQLite contacts (update in-place by email for idempotency without soft-delete inflation)
    existing = post_json(
        opener,
        f"{base_url}/?/Json/",
        {"Action": "Contacts", "Offset": 0, "Limit": 200, "Search": ""},
        auth_token,
    )
    existing_list = (existing.get("Result") or {}).get("List") or []
    existing_by_email: dict[str, str] = {}
    extra_ids: list[str] = []
    seed_emails = {c["email"].lower() for c in CONTACTS.get(email_addr, [])}
    for item in existing_list:
        if not isinstance(item, dict) or not item.get("id"):
            continue
        cid = str(item["id"])
        jcard_props = (item.get("jCard") or [None, []])[1]
        c_emails = [
            str(p[3]).lower()
            for p in jcard_props
            if isinstance(p, list) and len(p) > 3 and str(p[0]).lower() == "email"
        ]
        matched = next((em for em in c_emails if em in seed_emails), None)
        if matched and matched not in existing_by_email:
            existing_by_email[matched] = cid
        else:
            extra_ids.append(cid)

    if extra_ids:
        post_json(
            opener,
            f"{base_url}/?/Json/",
            {"Action": "ContactsDelete", "uids": ",".join(extra_ids)},
            auth_token,
        )

    for contact in CONTACTS.get(email_addr, []):
        jcard = build_jcard(email_addr, contact)
        uid = existing_by_email.get(contact["email"].lower(), "")
        res = post_json(
            opener,
            f"{base_url}/?/Json/",
            {
                "Action": "ContactSave",
                "uid": uid,
                "jCard": json.dumps(jcard),
            },
            auth_token,
        )
        if not (res.get("Result") or {}).get("Result"):
            raise RuntimeError(f"ContactSave failed for {contact['email']}: {res!r}")

    # 4. Sieve filters for Alice
    if email_addr == "alice@example.com":
        script_body = build_rainloop_sieve_script(SIEVE_FILTERS_ALICE)
        post_json(
            opener,
            f"{base_url}/?/Json/",
            {
                "Action": "FiltersScriptSave",
                "name": "rainloop.user",
                "body": script_body,
            },
            auth_token,
        )
        post_json(
            opener,
            f"{base_url}/?/Json/",
            {"Action": "FiltersScriptActivate", "name": "rainloop.user"},
            auth_token,
        )

    post_json(opener, f"{base_url}/?/Json/", {"Action": "Logout"}, auth_token)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", required=True)
    parser.add_argument("--project-name", default=os.environ.get("COMPOSE_PROJECT_NAME", "tester-env-snappymail"))
    parser.add_argument("--compose-file", required=True)
    parser.add_argument("--project-dir", required=True)
    args = parser.parse_args()

    base_url = args.base_url.rstrip("/")
    try:
        seed_imap(args.project_name, args.compose_file, args.project_dir)
        for email_addr, password in USERS.items():
            seed_user_webmail(base_url, email_addr, password)
        print("seed: populated IMAP mailboxes, identities, settings, SQLite contacts, and Sieve filters")
    except urllib.error.HTTPError as exc:
        print(
            f"ERROR: HTTP {exc.code} on {exc.url}: {exc.read().decode('utf-8', errors='replace')}",
            file=sys.stderr,
        )
        return 1
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
