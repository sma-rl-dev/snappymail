"""Deterministic seed dataset for SnappyMail (Northstar Labs / example.com)."""
from __future__ import annotations

USERS = {
    "alice@example.com": "AlicePass123!",
    "bob@example.com": "BobPass123!",
}

IDENTITIES = {
    "alice@example.com": [
        {
            "Id": "",
            "Label": "",
            "Email": "alice@example.com",
            "Name": "Alice Vance",
            "ReplyTo": "",
            "Bcc": "",
            "Signature": "--\nAlice Vance\nStaff Platform Engineer, Northstar Labs",
            "SignatureInsertBefore": False,
        },
        {
            "Id": "alice-releases",
            "Label": "Release Engineering",
            "Email": "alice@example.com",
            "Name": "Alice Vance (Release Ops)",
            "ReplyTo": "alice@example.com",
            "Bcc": "",
            "Signature": "--\nNorthstar Release Ops",
            "SignatureInsertBefore": False,
        },
    ],
    "bob@example.com": [
        {
            "Id": "",
            "Label": "",
            "Email": "bob@example.com",
            "Name": "Bob Rivera",
            "ReplyTo": "",
            "Bcc": "",
            "Signature": "--\nBob Rivera\nEngineering Manager, Northstar Labs",
            "SignatureInsertBefore": False,
        },
    ],
}

USER_SETTINGS = {
    "alice@example.com": {
        "MainAccountName": "Alice Vance",
        "MessagesPerPage": 20,
        "UseThreads": True,
        "ContactsAutosave": False,
    },
    "bob@example.com": {
        "MainAccountName": "Bob Rivera",
        "MessagesPerPage": 20,
        "UseThreads": True,
        "ContactsAutosave": False,
    },
}

CONTACTS = {
    "alice@example.com": [
        {
            "fn": "Bob Rivera",
            "n": ["Rivera", "Bob", "", "", ""],
            "email": "bob@example.com",
            "tel": "+1-415-555-0102",
            "org": ["Northstar Labs", "Engineering"],
            "title": "Engineering Manager",
            "note": "Leads checkout platform and release planning.",
        },
        {
            "fn": "Clara Chen",
            "n": ["Chen", "Clara", "", "", ""],
            "email": "clara.chen@northstar-design.example",
            "tel": "+1-415-555-0108",
            "org": ["Northstar Design", "Product Design"],
            "title": "Senior Product Designer",
            "note": "Design reviewer for billing and checkout flows.",
        },
        {
            "fn": "Devon Patel",
            "n": ["Patel", "Devon", "", "", ""],
            "email": "devon@cloudops.example",
            "tel": "+1-415-555-0114",
            "org": ["CloudOps", "Infrastructure"],
            "title": "Site Reliability Engineer",
            "note": "Primary contact for staging clusters and PostgreSQL backups.",
        },
        {
            "fn": "Elena Brooks",
            "n": ["Brooks", "Elena", "", "", ""],
            "email": "elena@northstar-hr.example",
            "tel": "+1-415-555-0120",
            "org": ["Northstar Labs", "People Operations"],
            "title": "Operations Lead",
            "note": "Coordinates launch milestones and engineering onboarding.",
        },
        {
            "fn": "Hannah Lind",
            "n": ["Lind", "Hannah", "", "", ""],
            "email": "accounts@fastmetrics.example",
            "tel": "+1-206-555-0144",
            "org": ["FastMetrics Inc", "Billing"],
            "title": "Account Representative",
            "note": "Telemetry vendor billing contact (account FM-4410).",
        },
        {
            "fn": "Marcus Webb",
            "n": ["Webb", "Marcus", "", "", ""],
            "email": "billing@acme-hosting.example",
            "tel": "+1-312-555-0190",
            "org": ["Acme Hosting", "Accounts Receivable"],
            "title": "Billing Specialist",
            "note": "Monthly cloud hosting statements and invoices.",
        },
        {
            "fn": "Priya Nair",
            "n": ["Nair", "Priya", "", "", ""],
            "email": "priya@qa-team.example",
            "tel": "+1-415-555-0135",
            "org": ["Northstar Labs", "Quality Assurance"],
            "title": "Lead QA Engineer",
            "note": "Maintains regression and payment integration suites.",
        },
    ],
    "bob@example.com": [
        {
            "fn": "Alice Vance",
            "n": ["Vance", "Alice", "", "", ""],
            "email": "alice@example.com",
            "tel": "+1-415-555-0101",
            "org": ["Northstar Labs", "Platform"],
            "title": "Staff Platform Engineer",
            "note": "Owner of Checkout API and release tooling.",
        },
        {
            "fn": "Elena Brooks",
            "n": ["Brooks", "Elena", "", "", ""],
            "email": "elena@northstar-hr.example",
            "tel": "+1-415-555-0120",
            "org": ["Northstar Labs", "People Operations"],
            "title": "Operations Lead",
            "note": "Coordinates hiring pipeline and launch sign-offs.",
        },
    ],
}

# Each folder is created and subscribed if missing, then populated deterministically.
USER_FOLDERS = {
    "alice@example.com": [
        "INBOX",
        "Drafts",
        "Sent",
        "Archive",
        "Trash",
        "Junk",
        "Projects",
        "Invoices",
    ],
    "bob@example.com": [
        "INBOX",
        "Drafts",
        "Sent",
        "Archive",
        "Trash",
        "Junk",
    ],
}

# Format for date: "YYYY-MM-DD HH:MM:SS" in UTC.
# Flags: tuple of IMAP flags, e.g. (), ("\\Seen",), ("\\Flagged",), ("\\Seen", "\\Flagged"), ("\\Draft", "\\Seen")
MAILBOX_MESSAGES = {
    "alice@example.com": {
        "INBOX": [
            {
                "id": "<msg-alice-inbox-01@example.com>",
                "from": "Bob Rivera <bob@example.com>",
                "to": "Alice Vance <alice@example.com>",
                "subject": "Q4 Checkout API Latency Review",
                "date": "2026-10-28 09:15:00",
                "flags": ("\\Flagged",),
                "body": (
                    "Hi Alice,\n\n"
                    "Can you review the p95 Checkout API latency traces before Thursday's release sync?\n"
                    "The redis-pool-v2 connection reuse patch dropped tail latency by 18% on staging.\n\n"
                    "Thanks,\nBob\n"
                ),
            },
            {
                "id": "<msg-alice-inbox-02@example.com>",
                "from": "Clara Chen <clara.chen@northstar-design.example>",
                "to": "Alice Vance <alice@example.com>",
                "cc": "Bob Rivera <bob@example.com>",
                "subject": "Design Review: Updated Billing Banner",
                "date": "2026-10-27 16:40:00",
                "flags": (),
                "body": (
                    "Hi Alice,\n\n"
                    "I uploaded the updated spacing tokens and copy for the invoice billing banner.\n"
                    "Please let me know if the inline warning state fits the new header grid.\n\n"
                    "Best,\nClara\n"
                ),
            },
            {
                "id": "<msg-alice-inbox-03@example.com>",
                "from": "Devon Patel <devon@cloudops.example>",
                "to": "Alice Vance <alice@example.com>",
                "subject": "Staging PostgreSQL Backup Verification",
                "date": "2026-10-26 11:05:00",
                "flags": (),
                "body": (
                    "Hello Alice,\n\n"
                    "Nightly snapshot pg-staging-20261026 completed in 4m12s and passed checksum verification.\n"
                    "Restore drill on replica-02 is scheduled for Friday morning.\n\n"
                    "Regards,\nDevon\n"
                ),
            },
            {
                "id": "<msg-alice-inbox-04@example.com>",
                "from": "Bob Rivera <bob@example.com>",
                "to": "Alice Vance <alice@example.com>",
                "cc": "Elena Brooks <elena@northstar-hr.example>",
                "in_reply_to": "<msg-alice-sent-01@example.com>",
                "references": "<msg-alice-inbox-05@example.com> <msg-alice-sent-01@example.com>",
                "subject": "Re: Q4 Launch Plan & Milestone Sign-off",
                "date": "2026-10-24 14:22:00",
                "flags": ("\\Seen", "\\Flagged"),
                "body": (
                    "Confirmed — let's lock the November 12 release window.\n"
                    "Please keep the checkout_v3 feature flag gated until Priya's load test signs off.\n\n"
                    "Bob\n"
                ),
            },
            {
                "id": "<msg-alice-inbox-05@example.com>",
                "from": "Elena Brooks <elena@northstar-hr.example>",
                "to": "Alice Vance <alice@example.com>, Bob Rivera <bob@example.com>",
                "subject": "Q4 Launch Plan & Milestone Sign-off",
                "date": "2026-10-24 09:30:00",
                "flags": ("\\Seen",),
                "body": (
                    "Hi team,\n\n"
                    "Here is the Q4 Launch Plan milestone checklist for Platform, Design, and QA.\n"
                    "Please reply with your readiness sign-off by end of day.\n\n"
                    "Thanks,\nElena\n"
                ),
            },
            {
                "id": "<msg-alice-inbox-06@example.com>",
                "from": "Marcus Webb <billing@acme-hosting.example>",
                "to": "Alice Vance <alice@example.com>",
                "subject": "October Cloud Hosting Statement - INV-2026-104",
                "date": "2026-10-21 18:10:00",
                "flags": ("\\Seen",),
                "body": (
                    "Hello Alice,\n\n"
                    "Your October cloud hosting summary is ready.\n"
                    "Reference: INV-2026-104\n"
                    "Amount Due: $1,420.00 USD (Net 30)\n\n"
                    "Acme Hosting Billing\n"
                ),
            },
            {
                "id": "<msg-alice-inbox-07@example.com>",
                "from": "Priya Nair <priya@qa-team.example>",
                "to": "Alice Vance <alice@example.com>",
                "subject": "Regression Suite Results for Build 3.3.2",
                "date": "2026-10-18 10:00:00",
                "flags": ("\\Seen",),
                "body": (
                    "Hi Alice,\n\n"
                    "Build 3.3.2 passed all 142 automated regression checks (0 failures, 0 skipped).\n"
                    "Payment webhook retry scenarios are verified.\n\n"
                    "Priya\n"
                ),
            },
            {
                "id": "<msg-alice-inbox-08@example.com>",
                "from": "Security Alerts <security@example.com>",
                "to": "Alice Vance <alice@example.com>",
                "subject": "Quarterly SSH Key Rotation Reminder for Staging Deploy Hosts",
                "date": "2026-10-12 08:45:00",
                "flags": ("\\Seen",),
                "body": (
                    "Team reminder:\n\n"
                    "Please rotate any ed25519 deploy keys older than 90 days before October 31.\n"
                    "Runbook reference: internal-sec-kb-204.\n"
                ),
            },
        ],
        "Sent": [
            {
                "id": "<msg-alice-sent-01@example.com>",
                "from": "Alice Vance <alice@example.com>",
                "to": "Bob Rivera <bob@example.com>, Elena Brooks <elena@northstar-hr.example>",
                "in_reply_to": "<msg-alice-inbox-05@example.com>",
                "references": "<msg-alice-inbox-05@example.com>",
                "subject": "Re: Q4 Launch Plan & Milestone Sign-off",
                "date": "2026-10-24 12:15:00",
                "flags": ("\\Seen",),
                "body": (
                    "Hi Elena and Bob,\n\n"
                    "Platform services and database migrations are ready for the November release window.\n"
                    "Pending final load test sign-off from QA.\n\n"
                    "Alice\n"
                ),
            },
            {
                "id": "<msg-alice-sent-02@example.com>",
                "from": "Alice Vance <alice@example.com>",
                "to": "Devon Patel <devon@cloudops.example>",
                "subject": "Staging Read Replica Capacity Request",
                "date": "2026-10-22 15:30:00",
                "flags": ("\\Seen",),
                "body": (
                    "Hi Devon,\n\n"
                    "Could we provision one extra read replica in staging ahead of next week's load tests?\n\n"
                    "Thanks,\nAlice\n"
                ),
            },
            {
                "id": "<msg-alice-sent-03@example.com>",
                "from": "Alice Vance <alice@example.com>",
                "to": "Clara Chen <clara.chen@northstar-design.example>",
                "subject": "Feedback on Error State Illustrations",
                "date": "2026-10-15 11:20:00",
                "flags": ("\\Seen",),
                "body": (
                    "Hi Clara,\n\n"
                    "The updated empty-state and retry illustrations look crisp on both desktop and mobile widths.\n\n"
                    "Alice\n"
                ),
            },
        ],
        "Drafts": [
            {
                "id": "<msg-alice-draft-01@example.com>",
                "from": "Alice Vance <alice@example.com>",
                "to": "Bob Rivera <bob@example.com>",
                "subject": "Draft: November On-Call Handoff Notes",
                "date": "2026-10-28 10:00:00",
                "flags": ("\\Draft", "\\Seen"),
                "body": (
                    "Hi Bob,\n\n"
                    "Draft handoff checklist for the November on-call rotation:\n"
                    "- Checkout API alert thresholds verified\n"
                    "- Staging backup verification automated\n"
                ),
            },
            {
                "id": "<msg-alice-draft-02@example.com>",
                "from": "Alice Vance <alice@example.com>",
                "to": "Priya Nair <priya@qa-team.example>",
                "subject": "Draft: Load Test Plan for Checkout API",
                "date": "2026-10-25 17:00:00",
                "flags": ("\\Draft", "\\Seen"),
                "body": (
                    "Hi Priya,\n\n"
                    "Target concurrency: 400 RPS sustained for 15 minutes with redis-pool-v2 enabled.\n"
                ),
            },
        ],
        "Archive": [
            {
                "id": "<msg-alice-archive-01@example.com>",
                "from": "Bob Rivera <bob@example.com>",
                "to": "Alice Vance <alice@example.com>",
                "subject": "Q3 Retrospective Action Items",
                "date": "2026-09-29 13:00:00",
                "flags": ("\\Seen",),
                "body": (
                    "Hi Alice,\n\n"
                    "Archived summary of our Q3 retrospective action items and owners.\n"
                ),
            },
            {
                "id": "<msg-alice-archive-02@example.com>",
                "from": "Marcus Webb <billing@acme-hosting.example>",
                "to": "Alice Vance <alice@example.com>",
                "subject": "September Cloud Hosting Statement - INV-2026-091",
                "date": "2026-09-18 16:45:00",
                "flags": ("\\Seen",),
                "body": (
                    "Hello Alice,\n\n"
                    "Statement INV-2026-091 ($1,380.00 USD) has been marked paid.\n"
                ),
            },
        ],
        "Trash": [
            {
                "id": "<msg-alice-trash-01@example.com>",
                "from": "Conference Digest <events@devtools-conf.example>",
                "to": "Alice Vance <alice@example.com>",
                "subject": "Early Bird Ticket Reminder (Expired)",
                "date": "2026-10-10 09:05:00",
                "flags": ("\\Seen",),
                "body": "Registration window for early bird passes closed on October 9.\n",
            },
        ],
        "Projects": [
            {
                "id": "<msg-alice-projects-01@example.com>",
                "from": "Devon Patel <devon@cloudops.example>",
                "to": "Alice Vance <alice@example.com>",
                "subject": "Project Atlas: Kubernetes 1.31 Upgrade Window",
                "date": "2026-10-27 14:10:00",
                "flags": (),
                "body": (
                    "Hi Alice,\n\n"
                    "Project Atlas cluster nodes are scheduled for Kubernetes 1.31 upgrade on Sunday 02:00 UTC.\n"
                ),
            },
            {
                "id": "<msg-alice-projects-02@example.com>",
                "from": "Priya Nair <priya@qa-team.example>",
                "to": "Alice Vance <alice@example.com>",
                "subject": "Project Atlas: Canary Smoke Checklist",
                "date": "2026-10-19 10:30:00",
                "flags": ("\\Seen",),
                "body": (
                    "Hi Alice,\n\n"
                    "Canary smoke checklist for Project Atlas passed in staging.\n"
                ),
            },
        ],
        "Invoices": [
            {
                "id": "<msg-alice-invoices-01@example.com>",
                "from": "Marcus Webb <billing@acme-hosting.example>",
                "to": "Alice Vance <alice@example.com>",
                "subject": "Invoice INV-2026-104 - Cloud Hosting",
                "date": "2026-10-20 09:00:00",
                "flags": ("\\Seen",),
                "body": (
                    "Invoice Number: INV-2026-104\n"
                    "Vendor: Acme Hosting\n"
                    "Total: $1,420.00 USD\n"
                ),
            },
            {
                "id": "<msg-alice-invoices-02@example.com>",
                "from": "Hannah Lind <accounts@fastmetrics.example>",
                "to": "Alice Vance <alice@example.com>",
                "subject": "Invoice FM-2026-088 - Telemetry Plan",
                "date": "2026-09-20 09:00:00",
                "flags": ("\\Seen",),
                "body": (
                    "Invoice Number: FM-2026-088\n"
                    "Vendor: FastMetrics Inc\n"
                    "Total: $640.00 USD\n"
                ),
            },
        ],
    },
    "bob@example.com": {
        "INBOX": [
            {
                "id": "<msg-bob-inbox-01@example.com>",
                "from": "Alice Vance <alice@example.com>",
                "to": "Bob Rivera <bob@example.com>",
                "subject": "Q4 Checkout API Metrics Snapshot",
                "date": "2026-10-28 09:20:00",
                "flags": ("\\Flagged",),
                "body": (
                    "Hi Bob,\n\n"
                    "Attached the latency histogram from redis-pool-v2 showing p95 at 42ms.\n\n"
                    "Alice\n"
                ),
            },
            {
                "id": "<msg-bob-inbox-02@example.com>",
                "from": "Alice Vance <alice@example.com>",
                "to": "Bob Rivera <bob@example.com>, Elena Brooks <elena@northstar-hr.example>",
                "subject": "Re: Q4 Launch Plan & Milestone Sign-off",
                "date": "2026-10-24 12:15:00",
                "flags": ("\\Seen",),
                "body": (
                    "Hi Elena and Bob,\n\n"
                    "Platform services and database migrations are ready for the November release window.\n"
                ),
            },
            {
                "id": "<msg-bob-inbox-03@example.com>",
                "from": "Elena Brooks <elena@northstar-hr.example>",
                "to": "Bob Rivera <bob@example.com>",
                "subject": "Engineering Hiring Pipeline Update",
                "date": "2026-10-20 11:00:00",
                "flags": ("\\Seen",),
                "body": (
                    "Hi Bob,\n\n"
                    "Two senior backend candidates are scheduled for final architecture interviews next week.\n"
                ),
            },
        ],
        "Sent": [
            {
                "id": "<msg-bob-sent-01@example.com>",
                "from": "Bob Rivera <bob@example.com>",
                "to": "Alice Vance <alice@example.com>",
                "subject": "Q4 Checkout API Latency Review",
                "date": "2026-10-28 09:15:00",
                "flags": ("\\Seen",),
                "body": (
                    "Hi Alice,\n\n"
                    "Can you review the p95 Checkout API latency traces before Thursday's release sync?\n"
                ),
            },
        ],
        "Drafts": [
            {
                "id": "<msg-bob-draft-01@example.com>",
                "from": "Bob Rivera <bob@example.com>",
                "to": "Alice Vance <alice@example.com>",
                "subject": "Draft: Q4 Roadmap Priorities",
                "date": "2026-10-27 17:30:00",
                "flags": ("\\Draft", "\\Seen"),
                "body": "Notes for Q4 engineering priorities:\n1. Checkout API resilience\n2. Atlas upgrade\n",
            },
        ],
    },
}

SIEVE_FILTERS_ALICE = [
    {
        "ID": "filter-invoices-acme",
        "Enabled": True,
        "Name": "Route Cloud Hosting Invoices",
        "Conditions": [
            {"Field": "From", "Type": "Contains", "Value": "billing@acme-hosting.example", "ValueSecond": ""},
            {"Field": "Subject", "Type": "Contains", "Value": "Invoice", "ValueSecond": ""},
        ],
        "ConditionsType": "All",
        "ActionType": "MoveTo",
        "ActionValue": "Invoices",
        "ActionValueSecond": "",
        "ActionValueThird": "",
        "ActionValueFourth": "",
        "Keep": True,
        "Stop": True,
        "MarkAsRead": False,
    },
    {
        "ID": "filter-project-atlas",
        "Enabled": True,
        "Name": "File Project Atlas Updates",
        "Conditions": [
            {"Field": "Subject", "Type": "Contains", "Value": "Project Atlas", "ValueSecond": ""},
        ],
        "ConditionsType": "Any",
        "ActionType": "MoveTo",
        "ActionValue": "Projects",
        "ActionValueSecond": "",
        "ActionValueThird": "",
        "ActionValueFourth": "",
        "Keep": True,
        "Stop": True,
        "MarkAsRead": False,
    },
    {
        "ID": "filter-archive-digest",
        "Enabled": False,
        "Name": "Auto-archive Digest Alerts",
        "Conditions": [
            {"Field": "From", "Type": "Contains", "Value": "events@devtools-conf.example", "ValueSecond": ""},
        ],
        "ConditionsType": "Any",
        "ActionType": "MoveTo",
        "ActionValue": "Archive",
        "ActionValueSecond": "",
        "ActionValueThird": "",
        "ActionValueFourth": "",
        "Keep": True,
        "Stop": True,
        "MarkAsRead": True,
    },
]
