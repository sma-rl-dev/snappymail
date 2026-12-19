#!/usr/bin/env python3
"""Verify SnappyMail HTTP UI, Admin API, identities, folders, messages, SQLite contacts, and Sieve filters."""
from __future__ import annotations

import argparse
import base64
import datetime as dt
import http.cookiejar
import json
import re
import sys
import urllib.error
import urllib.request

from seed_data import CONTACTS, IDENTITIES, MAILBOX_MESSAGES, SIEVE_FILTERS_ALICE, USER_FOLDERS, USERS


def make_opener() -> urllib.request.OpenerDirector:
    jar = http.cookiejar.CookieJar()
    return urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))


def fetch_text(
    opener: urllib.request.OpenerDirector,
    url: str,
    headers: dict[str, str] | None = None,
) -> tuple[int, str]:
    req = urllib.request.Request(url, method="GET", headers=headers or {})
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
    return json.loads(body)


def extract_app_data(raw: str) -> dict:
    text = raw.strip()
    if text.startswith("{"):
        return json.loads(text)
    m = re.search(r"window\.__rlAppData\s*=\s*(\{.*\})\s*;", text, re.DOTALL)
    if m:
        return json.loads(m.group(1))
    raise RuntimeError(f"Could not parse AppData payload: {text[:200]!r}")


def verify_web_ui(base_url: str) -> None:
    opener = make_opener()
    status, html = fetch_text(opener, f"{base_url}/")
    if status != 200 or "snappymail" not in html.lower():
        raise RuntimeError(f"Web UI check failed: status={status}")
    print("verify: web UI HTTP 200 OK")

    status, admin_html = fetch_text(opener, f"{base_url}/?admin")
    if status != 200 or "snappymail" not in admin_html.lower():
        raise RuntimeError(f"Admin UI check failed: status={status}")
    print("verify: admin UI HTTP 200 OK")


def verify_admin(base_url: str, admin_login: str, admin_password: str) -> None:
    opener = make_opener()
    status, raw = fetch_text(opener, f"{base_url}/?/AdminAppData/")
    if status != 200:
        raise RuntimeError(f"AdminAppData failed: status={status}")
    app_data = extract_app_data(raw)
    token = (app_data.get("System") or {}).get("token") or app_data.get("token") or ""
    if not token:
        raise RuntimeError("Missing CSRF token from AdminAppData")

    login_res = post_json(
        opener,
        f"{base_url}/?admin/Json/",
        {
            "Action": "AdminLogin",
            "Login": admin_login,
            "Password": admin_password,
        },
        token,
    )
    result = login_res.get("Result")
    if not isinstance(result, dict) or not result.get("Auth"):
        raise RuntimeError(f"Admin login failed: {login_res!r}")
    if result.get("weakPassword"):
        raise RuntimeError("Admin weakPassword flag is true (admin_password.txt present)")
    if not result.get("contactsEnable") or result.get("contactsPdoType") != "sqlite":
        raise RuntimeError(
            f"SQLite contacts not enabled: enable={result.get('contactsEnable')} type={result.get('contactsPdoType')}"
        )

    domains_res = post_json(
        opener,
        f"{base_url}/?admin/Json/",
        {"Action": "AdminDomainList", "includeAliases": "1"},
        token,
    )
    domains = [d.get("name") for d in (domains_res.get("Result") or []) if isinstance(d, dict)]
    if "example.com" not in domains:
        raise RuntimeError(f"example.com domain missing from AdminDomainList: {domains}")

    dom_load = post_json(
        opener,
        f"{base_url}/?admin/Json/",
        {"Action": "AdminDomainLoad", "name": "example.com"},
        token,
    )
    dom_cfg = dom_load.get("Result")
    if not isinstance(dom_cfg, dict):
        raise RuntimeError(f"AdminDomainLoad failed: {dom_load!r}")
    dom_test = post_json(
        opener,
        f"{base_url}/?admin/Json/",
        {
            "Action": "AdminDomainTest",
            "name": "example.com",
            "IMAP": dom_cfg.get("IMAP"),
            "SMTP": dom_cfg.get("SMTP"),
            "Sieve": dom_cfg.get("Sieve"),
            "whiteList": dom_cfg.get("whiteList", ""),
        },
        token,
    )
    test_res = dom_test.get("Result") or {}
    if not (test_res.get("Imap") and test_res.get("Smtp") and test_res.get("Sieve")):
        raise RuntimeError(f"AdminDomainTest failed (Imap/Smtp/Sieve): {dom_test!r}")
    print("verify: admin login, SQLite contacts, and example.com (IMAP+SMTP+Sieve) OK")


def login_user(base_url: str, email: str, password: str) -> tuple[urllib.request.OpenerDirector, str]:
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
        {"Action": "Login", "Email": email, "Password": password},
        token,
    )
    if not login_res.get("Result"):
        raise RuntimeError(f"User IMAP login failed for {email}: {login_res!r}")

    status, auth_raw = fetch_text(opener, f"{base_url}/?/AppData/")
    if status != 200:
        raise RuntimeError(f"Authenticated AppData failed: status={status}")
    auth_data = extract_app_data(auth_raw)
    if not auth_data.get("Auth"):
        raise RuntimeError(f"Expected Auth=true after login: {auth_data!r}")
    auth_token = (auth_data.get("System") or {}).get("token") or auth_data.get("token") or token
    return opener, auth_token


def verify_identities(
    opener: urllib.request.OpenerDirector,
    base_url: str,
    token: str,
    email: str,
) -> None:
    status, raw = fetch_text(
        opener,
        f"{base_url}/?/Json/0/AccountsAndIdentities",
        headers={"X-SM-Token": token},
    )
    if status != 200:
        raise RuntimeError(f"AccountsAndIdentities HTTP {status} for {email}")
    parsed = json.loads(raw)
    identities = (parsed.get("Result") or {}).get("Identities") or []
    by_id = {item.get("id", ""): item for item in identities if isinstance(item, dict)}

    for expected in IDENTITIES[email]:
        ident = by_id.get(expected["Id"])
        if not ident:
            raise RuntimeError(f"Missing identity {expected['Id']!r} for {email}: {identities!r}")
        if not ident.get("exists"):
            raise RuntimeError(f"Identity {expected['Id']!r} for {email} has exists=false (modal would popup)")
        if ident.get("name") != expected["Name"] or ident.get("email") != expected["Email"]:
            raise RuntimeError(f"Identity mismatch for {email}: got {ident!r}, expected {expected!r}")


def verify_folders_and_messages(
    opener: urllib.request.OpenerDirector,
    base_url: str,
    token: str,
    email: str,
) -> None:
    folders_res = post_json(opener, f"{base_url}/?/Json/", {"Action": "Folders"}, token)
    folder_coll = (folders_res.get("Result") or {}).get("@Collection")
    if not isinstance(folder_coll, list):
        raise RuntimeError(f"Unexpected Folders response for {email}: {folders_res!r}")
    folder_names = {f.get("fullName") for f in folder_coll if isinstance(f, dict)}
    for required in USER_FOLDERS[email]:
        if required not in folder_names:
            raise RuntimeError(f"Folder {required!r} missing for {email} from {sorted(folder_names)}")

    for folder, expected_msgs in MAILBOX_MESSAGES[email].items():
        list_res = post_json(
            opener,
            f"{base_url}/?/Json/",
            {
                "Action": "MessageList",
                "folder": folder,
                "offset": 0,
                "limit": 50,
                "useThreads": 0,
            },
            token,
        )
        coll = (list_res.get("Result") or {}).get("@Collection")
        if not isinstance(coll, list):
            raise RuntimeError(f"Unexpected MessageList for {email}/{folder}: {list_res!r}")
        if len(coll) != len(expected_msgs):
            raise RuntimeError(
                f"{email}/{folder}: expected {len(expected_msgs)} messages, got {len(coll)}"
            )

        expected_unread = sum(1 for m in expected_msgs if "\\Seen" not in m["flags"])
        expected_flagged = sum(1 for m in expected_msgs if "\\Flagged" in m["flags"])
        expected_drafts = sum(1 for m in expected_msgs if "\\Draft" in m["flags"])

        actual_unread = sum(1 for m in coll if "\\seen" not in [f.lower() for f in (m.get("flags") or [])])
        actual_flagged = sum(1 for m in coll if "\\flagged" in [f.lower() for f in (m.get("flags") or [])])
        actual_drafts = sum(1 for m in coll if "\\draft" in [f.lower() for f in (m.get("flags") or [])])

        if (actual_unread, actual_flagged, actual_drafts) != (expected_unread, expected_flagged, expected_drafts):
            raise RuntimeError(
                f"{email}/{folder} flag counts mismatch: "
                f"got unread={actual_unread} flagged={actual_flagged} draft={actual_drafts}, "
                f"expected unread={expected_unread} flagged={expected_flagged} draft={expected_drafts}"
            )

        actual_subjects = {m.get("subject") for m in coll}
        expected_subjects = {m["subject"] for m in expected_msgs}
        if actual_subjects != expected_subjects:
            raise RuntimeError(
                f"{email}/{folder} subjects mismatch: got {sorted(actual_subjects)}, expected {sorted(expected_subjects)}"
            )

        actual_dates = {m.get("subject"): m.get("dateTimestamp") for m in coll}
        for exp in expected_msgs:
            exp_ts = int(
                dt.datetime.strptime(exp["date"], "%Y-%m-%d %H:%M:%S")
                .replace(tzinfo=dt.timezone.utc)
                .timestamp()
            )
            if actual_dates.get(exp["subject"]) != exp_ts:
                raise RuntimeError(
                    f"{email}/{folder} timestamp mismatch for {exp['subject']!r}: "
                    f"got {actual_dates.get(exp['subject'])}, expected {exp_ts}"
                )


def verify_contacts(
    opener: urllib.request.OpenerDirector,
    base_url: str,
    token: str,
    email: str,
) -> None:
    contacts_res = post_json(
        opener,
        f"{base_url}/?/Json/",
        {"Action": "Contacts", "Offset": 0, "Limit": 100, "Search": ""},
        token,
    )
    res_obj = contacts_res.get("Result")
    if not isinstance(res_obj, dict):
        raise RuntimeError(f"Contacts query failed for {email}: {contacts_res!r}")
    expected_contacts = CONTACTS[email]
    actual_count = res_obj.get("Count")
    actual_list = res_obj.get("List") or []
    if actual_count != len(expected_contacts) or len(actual_list) != len(expected_contacts):
        raise RuntimeError(
            f"{email} contacts count mismatch: Count={actual_count}, len={len(actual_list)}, expected={len(expected_contacts)}"
        )

    actual_emails: set[str] = set()
    for item in actual_list:
        jcard = item.get("jCard") or []
        for prop in jcard[1] if len(jcard) > 1 else []:
            if prop[0].lower() == "email":
                actual_emails.add(prop[3])
    expected_emails = {c["email"] for c in expected_contacts}
    if actual_emails != expected_emails:
        raise RuntimeError(
            f"{email} contact emails mismatch: got {sorted(actual_emails)}, expected {sorted(expected_emails)}"
        )


def verify_filters_alice(
    opener: urllib.request.OpenerDirector,
    base_url: str,
    token: str,
) -> None:
    filters_res = post_json(opener, f"{base_url}/?/Json/", {"Action": "Filters"}, token)
    res_obj = filters_res.get("Result")
    if not isinstance(res_obj, dict):
        raise RuntimeError(f"ManageSieve Filters query failed: {filters_res!r}")
    scripts = res_obj.get("Scripts") or {}
    rl_script = scripts.get("rainloop.user")
    if not isinstance(rl_script, dict) or not rl_script.get("active"):
        raise RuntimeError(f"Expected active rainloop.user Sieve script: {scripts!r}")
    body = rl_script.get("body") or ""
    if "# RAINLOOP:SIEVE" not in body:
        raise RuntimeError("rainloop.user Sieve script missing # RAINLOOP:SIEVE marker")

    decoded_names: list[str] = []
    for match in re.finditer(r"BEGIN:HEADER([\s\S]+?)END:HEADER", body):
        raw_b64 = re.sub(r"\s+", "", match.group(1))
        decoded = json.loads(base64.b64decode(raw_b64).decode("utf-8"))
        decoded_names.append(decoded.get("Name", ""))
    expected_names = [f["Name"] for f in SIEVE_FILTERS_ALICE]
    if decoded_names != expected_names:
        raise RuntimeError(f"Sieve filter names mismatch: got {decoded_names}, expected {expected_names}")


def verify_user_state(base_url: str, email: str, password: str) -> None:
    opener, auth_token = login_user(base_url, email, password)
    verify_identities(opener, base_url, auth_token, email)
    verify_folders_and_messages(opener, base_url, auth_token, email)
    verify_contacts(opener, base_url, auth_token, email)
    if email == "alice@example.com":
        verify_filters_alice(opener, base_url, auth_token)
    post_json(opener, f"{base_url}/?/Json/", {"Action": "Logout"}, auth_token)
    print(
        f"verify: {email} identities ({len(IDENTITIES[email])}), "
        f"folders ({len(USER_FOLDERS[email])}), "
        f"messages ({sum(len(v) for v in MAILBOX_MESSAGES[email].values())}), "
        f"contacts ({len(CONTACTS[email])}) OK"
    )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", required=True)
    parser.add_argument("--admin-login", default="admin")
    parser.add_argument("--admin-password", default="SnappyAdmin123!")
    parser.add_argument("--user-email", default="alice@example.com")
    parser.add_argument("--user-password", default="AlicePass123!")
    args = parser.parse_args()

    base_url = args.base_url.rstrip("/")
    try:
        verify_web_ui(base_url)
        verify_admin(base_url, args.admin_login, args.admin_password)
        for email_addr, password in USERS.items():
            verify_user_state(base_url, email_addr, password)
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
