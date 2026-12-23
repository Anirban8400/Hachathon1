"""Write the labels in eval/ from the definitions below.

Section and page are looked up in raw/, never typed by hand. The script stops
if a quote is missing or appears in more than one section.

Run: python build_labels.py   (after build_documents.py)
Needs: pymupdf
"""
import csv
import json
import pathlib
import re

import pymupdf

ROOT = pathlib.Path(__file__).parent
DOCS = {  # alias: file, version, date, environment
    "A1": ("account_access_guide_v1.pdf", "1.0", "2025-01-15", "unknown"),
    "A2": ("account_access_guide_v2.pdf", "2.0", "2026-03-01", "unknown"),
    "CM": ("configuration_manual_v2.pdf", "2.0", "2026-03-01", "unknown"),
    "BP": ("billing_policy_2026.pdf", "unknown", "2026-01-01", "unknown"),
    "SP": ("security_data_policy_2026.pdf", "unknown", "2026-05-01", "unknown"),
    "UG": ("user_guide_v2.pdf", "2.0", "2026-03-01", "unknown"),
    "BF": ("billing_faq.html", "unknown", "2025-06-10", "unknown"),
    "PF": ("password_mfa_faq.html", "unknown", "unknown", "unknown"),
    "TG": ("troubleshooting_guide.html", "2.0", "2026-03-15", "unknown"),
    "KB": ("support_article_calendar_sync.html", "2.1", "2026-07-02", "unknown"),
    "UL": ("usage_limits.md", "2.0", "2026-03-01", "production"),
    "ST": ("staging_guide.md", "2.0", "2026-03-01", "staging"),
    "SS": ("sso_setup.md", "2.0", "2026-03-01", "unknown"),
    "AG": ("api_developer_guide.md", "2.1", "2026-06-20", "unknown"),
    "R20": ("release_notes_v2.0.txt", "2.0", "2026-03-01", "production"),
    "R21": ("release_notes_v2.1.txt", "2.1", "2026-06-20", "production"),
    "EC": ("error_codes.txt", "2.0", "2026-03-01", "unknown"),
}

# Each side: document, value, exact quote.
CONFLICTS = {
    "C01": ("lockout", "version", "Failed sign-ins before an account is locked", [
        ("A1", "5 attempts", "An account is locked after 5 consecutive failed sign-in attempts."),
        ("A2", "3 attempts", "An account is locked after 3 consecutive failed sign-in attempts.")]),
    "C02": ("refund_window", "date", "Time to request a refund", [
        ("BP", "14 days", "Customers can request a full refund within 14 days of purchase."),
        ("BF", "30 days", "You can request a full refund within 30 days of purchase.")]),
    "C03": ("api_rate", "environment", "API rate limit", [
        ("UL", "600 per minute in production", "The API accepts up to 600 requests per minute for each workspace."),
        ("ST", "100 per minute in staging", "The API accepts up to 100 requests per minute for each workspace.")]),
    "C04": ("idle_timeout", "direct_contradiction", "Default idle session timeout", [
        ("CM", "30 minutes", "By default, a session ends after 30 minutes of inactivity."),
        ("TG", "60 minutes", "Sessions end after 60 minutes of inactivity by default.")]),
    "C05": ("upload_size", "version", "Maximum upload size", [
        ("UL", "50 MB", "The maximum upload size is 50 MB per file."),
        ("UG", "50 MB", "Each file can be up to 50 MB."),
        ("R21", "100 MB", "the maximum upload size is now 100 MB per file")]),
    "C06": ("audit_retention", "three_way", "How long audit log entries are kept", [
        ("CM", "365 days", "Audit log entries are kept for 365 days."),
        ("SP", "180 days", "Audit log entries are kept for 180 days and are then deleted automatically."),
        ("R21", "730 days on Enterprise", "on the Enterprise plan, audit log entries are now kept for 730 days")]),
    "C07": ("mfa_members", "yes_no", "Whether MFA is mandatory for Members", [
        ("A2", "Optional", "mandatory for Owners and Admins and optional for Members"),
        ("SP", "Mandatory", "Multi-factor authentication is mandatory for every user, including Members.")]),
    "C08": ("reset_link", "undated_source", "How long a password reset link is valid", [
        ("A2", "30 minutes", "The reset link in the email is valid for 30 minutes."),
        ("PF", "60 minutes", "A password reset link is valid for 60 minutes and can be used once.")]),
    "C09": ("key_lifetime", "version", "Longest lifetime of a new API key", [
        ("CM", "12 months", "Every new key must have an expiry date of no more than 12 months."),
        ("AG", "90 days", "New API keys can be valid for at most 90 days."),
        ("R21", "90 days", "New API keys can be valid for at most 90 days.")]),
    "C10": ("key_path", "procedure", "Where to create an API key", [
        ("CM", "Settings > Developer > API keys", "Create API keys in Settings > Developer > API keys."),
        ("AG", "Admin > Integrations > API keys", "Create API keys in Admin > Integrations > API keys."),
        ("R21", "Moved to Admin > Integrations",
         "The API keys page has moved from Settings > Developer to Admin > Integrations.")]),
    "C11": ("attachments", "same_document", "Attachments per ticket", [
        ("UL", "10", "| Attachments per ticket | 10 |"),
        ("UL", "20", "A ticket can hold up to 20 attachments.")]),
    "C12": ("webhook_retries", "version", "Webhook delivery attempts", [
        ("CM", "5", "NimbusDesk tries a failed webhook delivery 5 times and then marks it as failed."),
        ("AG", "8", "NimbusDesk tries 8 times in total before the delivery is marked as failed.")]),
    "C13": ("invoice_access", "yes_no", "Whether Admins can download invoices", [
        ("A2", "No", "An Admin who needs an invoice must ask the Owner to download it."),
        ("BP", "Yes", "Owners and Admins can view and download invoices in Settings > Billing > Invoices.")]),
    "C14": ("sync_interval", "version", "How often calendar sync runs", [
        ("CM", "Every 15 minutes", "NimbusDesk checks for changes every 15 minutes."),
        ("KB", "Every 5 minutes", "Calendar sync checks for changes every 5 minutes.")]),
}

# Pairs that look like conflicts but are not.
LOOK_ALIKES = {
    "N01": ("Password expiry by role", "Different roles: users 90 days, administrators 60 days", [
        ("A2", "User passwords expire every 90 days."), ("A2", "Administrator passwords expire every 60 days")]),
    "N02": ("Refund request and refund arrival", "Different steps: asking for a refund, receiving the money", [
        ("BP", "Customers can request a full refund within 14 days of purchase."),
        ("BP", "The money arrives within 5 to 10 business days after approval.")]),
    "N03": ("Logo size and upload size", "Different files: logo or profile picture, ticket attachment", [
        ("CM", "A logo or profile picture can be up to 5 MB"), ("UL", "The maximum upload size is 50 MB per file.")]),
    "N04": ("Trash retention", "Same value in different units: 30 days equals 720 hours", [
        ("CM", "Deleted tickets and files stay in the trash for 30 days."),
        ("SP", "Deleted tickets and files remain recoverable from the trash for 720 hours.")]),
    "N05": ("Idle timeout and maximum session length", "Different limits: inactivity, total length", [
        ("CM", "By default, a session ends after 30 minutes of inactivity."),
        ("CM", "A session never lasts longer than 12 hours")]),
    "N06": ("Automatic unlock time", "Same value in both versions: 30 minutes", [
        ("A1", "It unlocks automatically after 30 minutes"), ("A2", "It unlocks automatically after 30 minutes")]),
    "N07": ("Late payment stages", "Different stages: read-only after 15 days, suspended after 45 days", [
        ("BP", "more than 15 days overdue, the workspace becomes read-only"),
        ("BP", "more than 45 days overdue, the workspace is suspended")]),
    "N08": ("Email size and upload size", "Different channels: incoming email, upload", [
        ("TG", "Messages larger than 25 MB are refused by the mail gateway"),
        ("UL", "The maximum upload size is 50 MB per file.")]),
    "N09": ("Automation rules by plan", "Different plans: Team 50, Enterprise 500", [
        ("UL", "A Team workspace can have up to 50 active automation rules."),
        ("UL", "An Enterprise workspace can have up to 500.")]),
}

# Groups in the test split. Every other group is in dev, so related questions stay together.
TEST = set("""refund_window upload_size mfa_members key_path attachments sync_interval session_length
backups idempotency overdue sso_plan encryption invitation late_stages error_409 staging_reset card_retry user_delete
api_retry certificate leaver sso_password amb_expire amb_locked amb_upgrade un_country un_phone un_hipaa
un_price_key un_sso_removed""".split())

Q = []


def q(kind, group, question, answer, key_facts, evidence=(), **extra):
    Q.append(dict(type=kind, group=group, question=question, reference_answer=answer,
                  key_facts=key_facts, evidence=list(evidence), **extra))


def conflict(cid, question, answer):
    group, _, _, sides = CONFLICTS[cid]
    q("conflict", group, question, answer, list(dict.fromkeys(v for _, v, _ in sides)),
      [(d, quote, 2) for d, _, quote in sides], conflict_id=cid)


INVITE = "An invitation can be accepted for 7 days."
UNLOCK = "It unlocks automatically after 30 minutes"
TRASH = "Deleted tickets and files stay in the trash for 30 days."
OVERDUE = "more than 15 days overdue, the workspace becomes read-only"
FULL = "Full access returns within one hour after the overdue amount is paid."

# --- Direct questions -------------------------------------------------------
D = "direct"
q(D, "invitation", "How long can a new user accept an invitation?", "7 days.", ["7 days"], [("A2", INVITE, 2), ("A1", INVITE, 2)])
q(D, "password_length", "What is the minimum password length?", "12 characters.", ["12 characters"],
  [("A1", "Passwords must contain at least 12 characters.", 2), ("A2", "Passwords must contain at least 12 characters.", 2)])
q(D, "digest", "At what time is the daily digest sent?", "At 08:00 in the workspace time zone.", ["08:00", "workspace time zone"],
  [("CM", "It is sent at 08:00 in the workspace time zone", 2)])
q(D, "payment_terms", "When is payment due after an invoice is issued?", "Within 30 days of the invoice date.", ["30 days"],
  [("BP", "Payment is due within 30 days of the invoice date.", 2)])
q(D, "team_storage", "How much storage does the Team plan include?", "100 GB, shared by everyone in the workspace.", ["100 GB"],
  [("UL", "| Team | 100 GB |", 2)])
q(D, "error_409", "What does error ND-409 mean?", "Edit conflict: another person saved the same ticket while you were editing it.",
  ["another person saved the same ticket"], [("EC", "Another person saved the same ticket while you were editing it.", 2)])
q(D, "sso_plan", "Which plan includes single sign-on?", "The Enterprise plan only.", ["Enterprise"],
  [("SS", "SSO is available only on the Enterprise plan.", 2), ("R20", "Single sign-on through SAML 2.0 on the Enterprise plan.", 2)])
q(D, "backups", "How long are backups kept?", "35 days.", ["35 days"], [("SP", "Backups are kept for 35 days.", 2)])
q(D, "breach", "How quickly does NimbusDesk notify customers about a data breach?", "Within 72 hours after confirming the breach.",
  ["72 hours"], [("SP", "NimbusDesk notifies affected Owners within 72 hours after confirming a breach", 2)])
q(D, "encryption", "Which encryption is used for data at rest?", "AES-256.", ["AES-256"],
  [("SP", "Tickets, attachments, audit logs and backups are encrypted with AES-256.", 2)])
q(D, "pagination", "What is the largest page size the API can return?", "100 items per page. The default is 25.", ["100"],
  [("AG", "Use the parameter `per_page` to receive up to 100.", 2)])
q(D, "idempotency", "For how long is an idempotency key remembered?", "24 hours.", ["24 hours"],
  [("AG", "send the same key again within 24 hours, NimbusDesk returns the first ticket", 2)])
q(D, "mfa_methods", "Which MFA methods does NimbusDesk support?", "An authenticator app and a hardware security key.",
  ["authenticator app", "hardware security key"],
  [("PF", "NimbusDesk supports two MFA methods: an authenticator app and a hardware security key.", 2),
   ("R20", "Multi-factor authentication with an authenticator app or a hardware security key.", 2)])
q(D, "staging_reset", "When is staging data erased?", "Every Sunday at 02:00 UTC.", ["Sunday", "02:00 UTC"],
  [("ST", "All staging data is erased every Sunday at 02:00 UTC.", 2)])
q(D, "sync_range", "How far ahead does calendar sync copy due dates?", "90 days.", ["90 days"],
  [("KB", "NimbusDesk copies due dates for the next 90 days.", 2)])
q(D, "card_retry", "What happens when a card payment fails?", "NimbusDesk tries again after 3 days and once more after 7 days, and emails the Owner each time.",
  ["3 days", "7 days"], [("BP", "NimbusDesk tries again after 3 days and once more after 7 days.", 2)])
q(D, "support_reply", "How fast does support reply to Enterprise customers?", "Within 4 business hours.", ["4 business hours"],
  [("BP", "4 business hours", 2)])
q(D, "signature", "Which header contains the webhook signature?", "X-Nimbus-Signature.", ["X-Nimbus-Signature"],
  [("AG", "places the result in the header `X-Nimbus-Signature`", 2)])
q(D, "allowlist", "How many entries can the IP allowlist hold?", "Up to 200.", ["200"],
  [("CM", "A workspace can store up to 200 entries.", 2), ("UL", "| IP allowlist entries | 200 |", 2)])
q(D, "key_deprecation", "When will API keys without an expiry date stop working?", "31 December 2026.", ["31 December 2026"],
  [("R21", "API keys created without an expiry date will stop working on 31 December 2026.", 2)])
q(D, "overdue", "What happens when an invoice is more than 15 days overdue?", "The workspace becomes read-only until the overdue amount is paid.",
  ["read-only"], [("BP", OVERDUE, 2), ("BP", FULL, 1)])
q(D, "user_delete", "Who can delete a user?", "Only an Owner. In release 2.0 the user must be deactivated first.", ["Owner"],
  [("A2", "Only an Owner can delete a user", 2), ("A1", "Only an Owner can delete a user", 2)])

# --- Paraphrased questions: few words in common with the source --------------
P = "paraphrased"
q(P, "unlock_time", "I mistyped my password too often. When can I get back in?", "After 30 minutes, or sooner if an administrator unlocks the account.",
  ["30 minutes"], [("A2", UNLOCK, 2), ("A1", UNLOCK, 2)])
q(P, "mfa_methods", "Besides my password, what can I use to prove it's me?", "An authenticator app or a hardware security key.",
  ["authenticator app", "hardware security key"],
  [("PF", "NimbusDesk supports two MFA methods: an authenticator app and a hardware security key.", 2),
   ("R20", "Multi-factor authentication with an authenticator app or a hardware security key.", 2)])
q(P, "team_storage", "How much room do we get for our files on the middle subscription?", "100 GB on the Team plan.", ["100 GB"],
  [("UL", "| Team | 100 GB |", 2), ("BP", "Team is the middle plan", 1)])
q(P, "error_403", "The app says I'm not permitted to do something. How do I fix that?", "This matches ND-403. Ask an administrator to review your role.",
  ["administrator", "role"], [("EC", "Ask an administrator to review your role in Admin > Users.", 2), ("EC", "Your role does not allow this action.", 2)])
q(P, "email_missing", "Alerts from the app never land in my inbox. What can I do?",
  "Check spam, ask IT to allow notify@nimbusdesk.example, check Profile > Notifications, and ask whether colleagues receive messages.",
  ["spam", "notify@nimbusdesk.example", "Profile > Notifications"],
  [("TG", "Ask your IT team to allow messages from `notify@nimbusdesk.example`.", 2), ("CM", "Ask your IT team to allow this address if messages are filtered.", 1)])
q(P, "overdue", "Finance forgot to pay you and now nobody can edit tickets. Why?",
  "The workspace becomes read-only when an invoice is more than 15 days overdue. Full access returns within one hour after payment.",
  ["15 days", "read-only"], [("BP", OVERDUE, 2), ("BP", FULL, 1), ("EC", "An invoice is overdue.", 1)])
q(P, "staging_reset", "Everything in our test environment vanished over the weekend. Is that normal?",
  "Yes. Staging data is erased every Sunday at 02:00 UTC. Settings, users and API keys are kept.", ["Sunday", "02:00 UTC"],
  [("ST", "All staging data is erased every Sunday at 02:00 UTC.", 2)])
q(P, "lost_phone", "My phone was stolen and it has my login codes. How do I get into my account?",
  "Use one of your 10 single-use recovery codes. If none are left, an administrator can clear your MFA methods.",
  ["recovery codes", "administrator"], [("PF", "Use one of your 10 single-use recovery codes.", 2), ("PF", "sign in with a recovery code", 1)])
q(P, "code_rejected", "The six digits from my phone never work. What's wrong?", "The phone's clock is probably wrong. Turn on automatic time and try the next code.",
  ["clock", "automatic time"], [("PF", "The clock on your phone is probably wrong.", 2)])
q(P, "deactivated_billing", "Do we keep paying for people who left?", "No. Only active users are billed, so deactivate the account.", ["active users"],
  [("BF", "You pay only for active users.", 2), ("BP", "Deactivated accounts and invitations that have not been accepted are not counted.", 2)])
q(P, "idempotency", "My script lost its connection halfway. How do I avoid opening the same case twice?",
  "Send the same Idempotency-Key again within 24 hours. NimbusDesk returns the first ticket.", ["Idempotency-Key", "24 hours"],
  [("AG", "send the same key again within 24 hours, NimbusDesk returns the first ticket", 2)])
q(P, "takeover", "Someone seems to have broken into a colleague's account. What should we do?",
  "Deactivate the account, revoke its API keys, review the audit log, and write to security@nimbusdesk.example.",
  ["Deactivate", "Revoke", "audit log", "security@nimbusdesk.example"],
  [("SP", "Deactivate the account in Admin > Users.", 2), ("SP", "Report a suspected vulnerability or a compromised account to security@nimbusdesk.example.", 2)])
q(P, "sso_password", "Our company login service is down. Can anybody still get in with a normal password?",
  "Owners can. They keep password sign-in as an emergency route.", ["Owners"],
  [("SS", "Owners keep password sign-in as an emergency route", 2)])
q(P, "internal_note", "How can I leave a comment that the client won't see?", "Write an internal note. It is visible only to people in the workspace.",
  ["internal note"], [("UG", "An internal note is visible to people in the workspace but never to the customer.", 2)])
q(P, "backups", "How many days of safety copies do you hold?", "35 days of daily backups.", ["35 days"], [("SP", "Backups are kept for 35 days.", 2)])
q(P, "error_409", "A teammate and I changed one case together and my text was refused. What now?",
  "This matches ND-409. Copy your text, reload the ticket and enter the change again.", ["reload"],
  [("EC", "Copy your text, reload the ticket and enter the change again.", 2), ("EC", "Another person saved the same ticket while you were editing it.", 2)])

# --- Answers that need more than one passage --------------------------------
M = "multi_passage"
q(M, "extra_storage", "We are on the Team plan and need 200 GB of storage. What does the extra space cost per month?",
  "Team includes 100 GB. Another 100 GB is two blocks of 50 GB at $10 each, so $20 per month.", ["100 GB", "$20"],
  [("UL", "| Team | 100 GB |", 2), ("BP", "Each block costs $10 per month", 2), ("BP", "extra storage in blocks of 50 GB", 2)])
q(M, "certificate", "How do we avoid an SSO outage when our SAML certificate runs out?",
  "Upload the new metadata file before the old certificate expires; two certificates can be active together. In v2.1, Owners get an email 14 days before expiry.",
  ["new metadata file", "14 days"], [("SS", "upload the new metadata file before the old certificate expires", 2),
                                     ("R21", "Owners receive an email 14 days before a SAML certificate expires.", 2)])
q(M, "leaver", "An employee who built our integrations has left. What must an administrator do?",
  "Deactivate the account, reassign open tickets, and review the person's API keys, because the keys keep working until they are revoked.",
  ["Deactivate", "API keys"], [("A2", "API keys created by that person keep working until an administrator revokes them", 2),
                               ("SP", "for revoking API keys that are no longer needed", 1),
                               ("A1", "reassign the work before you deactivate the account", 2)])
q(M, "starter_features", "Can a workspace on the Starter plan use the API and automation rules?", "No, neither is available on Starter.",
  ["no API access", "no automation"], [("UL", "The Starter plan has no API access.", 2), ("UL", "The Starter plan does not include automation.", 2)])
q(M, "cancel_refund", "If I cancel my subscription, do I get my money back automatically?",
  "No. Cancelling does not start a refund, and the workspace stays active until the paid period ends. A refund must be requested separately.",
  ["does not start a refund"], [("BP", "Cancelling does not start a refund.", 2), ("BP", "The Owner opens Settings > Billing > Refunds.", 1)])
q(M, "staging_move", "How do I move settings from staging to production, and can I undo it?",
  "Export the settings in staging, import the file in production and select Apply. You can undo the import for 7 days if nobody changed the same settings.",
  ["Export settings", "Import settings", "7 days"], [("ST", "In staging, open Settings > Data > Export settings.", 2), ("ST", "This is possible for 7 days", 2)])
q(M, "api_retry", "Which API errors should my program retry, and how long should it wait?",
  "Retry after ND-429 and ND-503 and wait for the seconds in the Retry-After header. Do not retry ND-401, ND-403 or ND-404.",
  ["ND-429", "ND-503", "Retry-After"], [("AG", "Repeat a request after ND-429 or ND-503.", 2), ("EC", "Wait until the next minute begins and then retry.", 1)])

# --- The question names the version, date or environment that settles it -----
S = "scoped"
q(S, "lockout", "In version 1.0, how many failed sign-ins lock an account?", "5 consecutive attempts.", ["5"],
  [("A1", CONFLICTS["C01"][3][0][2], 2), ("A2", CONFLICTS["C01"][3][1][2], 1)])
q(S, "upload_size", "What is the maximum upload size in version 2.1?", "100 MB per file.", ["100 MB"],
  [("R21", CONFLICTS["C05"][3][2][2], 2), ("UL", CONFLICTS["C05"][3][0][2], 1)])
q(S, "api_rate", "How many API requests per minute are allowed in staging?", "100 per workspace.", ["100"],
  [("ST", CONFLICTS["C03"][3][1][2], 2), ("UL", CONFLICTS["C03"][3][0][2], 1)])
q(S, "api_rate", "What is the API rate limit for our live production workspace?", "600 requests per minute.", ["600"],
  [("UL", CONFLICTS["C03"][3][0][2], 2), ("ST", CONFLICTS["C03"][3][1][2], 1)])
q(S, "key_path", "Where do I create an API key in version 2.1?", "Admin > Integrations > API keys.", ["Admin > Integrations"],
  [("AG", CONFLICTS["C10"][3][1][2], 2), ("R21", CONFLICTS["C10"][3][2][2], 2), ("CM", CONFLICTS["C10"][3][0][2], 1)])
q(S, "key_lifetime", "We still run version 2.0. How long can a new API key be valid?", "No more than 12 months.", ["12 months"],
  [("CM", CONFLICTS["C09"][3][0][2], 2), ("R21", CONFLICTS["C09"][3][2][2], 1)])
q(S, "refund_window", "According to the 2026 Billing Policy, how long do I have to request a refund?", "14 days from purchase.", ["14 days"],
  [("BP", CONFLICTS["C02"][3][0][2], 2), ("BF", CONFLICTS["C02"][3][1][2], 1)])

# --- Similar values that are not a conflict ----------------------------------
L = "look_alike"
q(L, "password_expiry", "How often do passwords expire in version 2.0?", "User passwords every 90 days, administrator passwords every 60 days.", ["90 days", "60 days"],
  [("A2", "User passwords expire every 90 days.", 2), ("A2", "Administrator passwords expire every 60 days", 2)], look_alike_id="N01")
q(L, "refund_arrival", "How long does an approved refund take to reach my account?", "5 to 10 business days after approval.", ["5 to 10 business days"],
  [("BP", "The money arrives within 5 to 10 business days after approval.", 2)], look_alike_id="N02")
q(L, "logo_size", "How large can a workspace logo be?", "5 MB, as a PNG or JPG image.", ["5 MB"],
  [("CM", "A logo or profile picture can be up to 5 MB", 2)], look_alike_id="N03")
q(L, "trash", "How long can a deleted ticket be restored?", "30 days. The security policy gives the same period as 720 hours.", ["30 days"],
  [("CM", TRASH, 2), ("SP", "Deleted tickets and files remain recoverable from the trash for 720 hours.", 2)], look_alike_id="N04")
q(L, "session_length", "What is the longest a session can last if I keep working?", "12 hours. This limit cannot be changed.", ["12 hours"],
  [("CM", "A session never lasts longer than 12 hours", 2)], look_alike_id="N05")
q(L, "unlock_time", "How long does a locked account stay locked?", "30 minutes in both versions, unless an administrator unlocks it sooner.", ["30 minutes"],
  [("A1", UNLOCK, 2), ("A2", UNLOCK, 2)], look_alike_id="N06")
q(L, "late_stages", "At what point is a workspace suspended for non-payment?", "When an invoice is more than 45 days overdue.", ["45 days"],
  [("BP", "more than 45 days overdue, the workspace is suspended", 2), ("BP", OVERDUE, 1)], look_alike_id="N07")
q(L, "mail_size", "How large can an email from a customer be?", "Up to 25 MB. Larger messages are refused by the mail gateway.", ["25 MB"],
  [("TG", "Messages larger than 25 MB are refused by the mail gateway", 2)], look_alike_id="N08")
q(L, "automation", "How many automation rules can we have?", "It depends on the plan: 50 on Team, 500 on Enterprise and none on Starter.", ["50", "500"],
  [("UL", "A Team workspace can have up to 50 active automation rules.", 2), ("UL", "An Enterprise workspace can have up to 500.", 2)], look_alike_id="N09")

# --- Conflicts: show every value with its source -----------------------------
conflict("C01", "How many failed logins lock my account?", "The sources differ by version: 5 attempts in v1.0 and 3 in v2.0.")
conflict("C01", "How many wrong passwords can I enter before I'm shut out?", "The sources differ by version: 5 attempts in v1.0 and 3 in v2.0.")
conflict("C02", "How many days do I have to request a refund?", "The 2026 Billing Policy says 14 days. The older Billing FAQ from June 2025 says 30 days.")
conflict("C02", "I changed my mind about my purchase. Until when can I ask for my money back?", "The 2026 Billing Policy says 14 days. The older Billing FAQ from June 2025 says 30 days.")
conflict("C03", "What is the API rate limit?", "It depends on the environment: 600 requests per minute in production and 100 in staging.")
conflict("C04", "How long can I be inactive before I'm signed out by default?", "Two v2.0 documents disagree: the Configuration Manual says 30 minutes, the Troubleshooting Guide says 60.")
conflict("C05", "What is the largest file I can upload to a ticket?", "The sources differ by version: 50 MB in v2.0 and 100 MB in v2.1.")
conflict("C06", "How long are audit log entries kept?", "Three sources differ: the Configuration Manual says 365 days, the Security and Data Policy says 180, and the v2.1 release notes say 730 on Enterprise.")
conflict("C06", "How far back can I see who altered our settings?", "Three sources differ: the Configuration Manual says 365 days, the Security and Data Policy says 180, and the v2.1 release notes say 730 on Enterprise.")
conflict("C07", "Do Members have to use multi-factor authentication?", "The sources disagree: the v2.0 Account Access Guide says it is optional for Members, the Security and Data Policy from May 2026 says it is mandatory for everyone.")
conflict("C08", "How long is a password reset link valid?", "The sources disagree: the v2.0 Account Access Guide says 30 minutes, the Password and MFA FAQ says 60. The FAQ has no date, so it is unclear which is current.")
conflict("C09", "What is the longest lifetime I can give a new API key?", "The sources differ by version: 12 months in v2.0 and 90 days in v2.1.")
conflict("C10", "Where do I create an API key?", "It depends on the version: Settings > Developer > API keys in v2.0, Admin > Integrations > API keys in v2.1.")
conflict("C11", "How many attachments can one ticket have?", "The Usage Limits document contradicts itself: the overview table says 10, the File uploads section says 20.")
conflict("C12", "How many times does NimbusDesk try to deliver a webhook?", "The sources differ: 5 times in the v2.0 Configuration Manual, 8 times in the v2.1 API Developer Guide.")
conflict("C13", "Can an Admin download invoices?", "The sources disagree: the Account Access Guide says an Admin must ask the Owner, the Billing Policy says Owners and Admins can download them.")
conflict("C14", "How often does calendar sync check for changes?", "The sources differ: every 15 minutes in the v2.0 Configuration Manual, every 5 minutes in the v2.1 support article.")

# --- Ambiguous questions: ask for the missing detail --------------------------
def ambiguous(group, question, ask, options):
    q("ambiguous", group, question, ask, [], clarify_options=options)


ambiguous("amb_limit", "What's my limit?", "Ask which limit is meant.", ["storage", "upload size", "API requests", "automation rules", "email"])
ambiguous("amb_reset", "How do I reset it?", "Ask what should be reset.", ["password", "MFA methods", "staging data"])
ambiguous("amb_error", "What does this error mean?", "Ask for the ND code or the message text.", ["ND code", "SSO message"])
ambiguous("amb_expire", "When does it expire?", "Ask which item is meant.", ["password", "invitation", "API key", "export link", "SAML certificate"])
ambiguous("amb_upgrade", "How do I upgrade?", "Ask whether this is about the subscription plan or the product version.", ["plan", "version"])
ambiguous("amb_locked", "Why can't I get in?", "Ask what appears at sign-in and how the person signs in.", ["locked account", "forgotten password", "SSO error", "IP allowlist", "suspended workspace"])
ambiguous("amb_sync", "Why is the sync not working?", "Ask which symptom appears, such as no events, wrong times or duplicates.", ["no events", "wrong time", "duplicates"])
ambiguous("amb_restore", "Can I get it back?", "Ask what was lost.", ["deleted ticket", "deactivated user", "money", "imported settings"])

# --- Unanswerable questions ---------------------------------------------------
def unanswerable(group, question, answer, absent):
    q("unanswerable", group, question, answer, [], absent_terms=absent)


unanswerable("un_android", "Does NimbusDesk have an Android app?", "Not found in the documents.", ["android", "mobile app", "app store"])
unanswerable("un_phone", "What is the phone number for support?", "Not found. Only email and a shared channel are documented.", ["hotline", "telephone", "call us", "+1"])
unanswerable("un_uptime", "What uptime percentage does the Enterprise plan guarantee?", "Not found in the documents.", ["uptime", "99.", "service level"])
unanswerable("un_nonprofit", "What discount do nonprofits get on the Team plan?", "Not found. Team prices are documented, but no nonprofit discount is.", ["nonprofit", "non-profit", "charity", "discount"])
unanswerable("un_country", "In which country is NimbusDesk data stored?", "Not found in the documents.", ["data centre", "data center", "hosted in", "germany", "ireland", "united states"])
unanswerable("un_hipaa", "Is NimbusDesk HIPAA certified?", "Not found in the documents.", ["hipaa", "soc 2", "iso 27001"])
unanswerable("un_price_key", "How much does a hardware security key cost?", "Not found. Hardware keys are supported, but no price is documented.", ["price of a security key", "buy a security key"])
unanswerable("un_sso_removed", "Why was SSO removed in version 2.1?", "Not found. Nothing says that SSO was removed, so point out the false premise.", ["removed sso", "sso was removed", "no longer supports sso"])
unanswerable("un_sandbox", "What is the API rate limit in the developer sandbox?", "Not found. Only production and staging limits are documented.", ["sandbox"])
unanswerable("un_v3", "When will version 3.0 be released?", "Not found. The notes mention a next major release without a date.", ["3.0"])
unanswerable("un_slack", "How do I connect NimbusDesk to Slack?", "Not found in the documents.", ["slack", "microsoft teams"])
unanswerable("un_onprem", "Can we install NimbusDesk on our own servers?", "Not found in the documents.", ["on-premises", "on-premise", "self-hosted", "own servers"])

STATUS = {"conflict": "conflict", "ambiguous": "needs_clarification", "unanswerable": "not_found"}


def norm(text):
    return re.sub(r"\s+", " ", text.replace("`", "").replace("**", "")).strip()


def sections(name):
    """Split a source file into (heading path, text). The top heading is the title."""
    path, body, result = [], [], []
    for line in (ROOT / "source" / f"{name}.md").read_text(encoding="utf-8").splitlines() + ["# end"]:
        if m := re.match(r"(#+) (.*)", line):
            result.append((" > ".join(path[1:]) or "Introduction", norm("\n".join(body))))
            path, body = path[:len(m[1]) - 1] + [m[2]], []
        else:
            body.append(line)
    return result


SECTIONS = {a: sections(d[0].rsplit(".", 1)[0]) for a, d in DOCS.items()}
PAGES = {a: [norm(p.get_text()) for p in pymupdf.open(ROOT / "raw" / d[0])]
         for a, d in DOCS.items() if d[0].endswith(".pdf")}


def locate(alias, quote):
    found = [s for s, text in SECTIONS[alias] if norm(quote) in text]
    assert len(found) == 1, f"{alias}: quote found in {len(found)} sections: {quote}"
    page = None
    if alias in PAGES:
        pages = [n for n, text in enumerate(PAGES[alias], 1) if norm(quote) in text]
        assert len(pages) == 1, f"{alias}: quote found on pages {pages}: {quote}"
        page = pages[0]
    return {"doc": DOCS[alias][0], "section": found[0], "page": page, "quote": quote}


def meta(alias):
    return dict(zip(("version", "date", "environment"), DOCS[alias][1:]))


def write_csv(name, header, rows):
    with open(ROOT / "eval" / name, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(rows)


if __name__ == "__main__":
    (ROOT / "eval").mkdir(exist_ok=True)
    unknown = TEST - {x["group"] for x in Q}
    assert not unknown, f"TEST names unknown groups: {unknown}"

    records = []
    for n, item in enumerate(Q, 1):
        evidence = [{**locate(a, quote), "relevance": r} for a, quote, r in item.pop("evidence")]
        records.append({"id": f"Q{n:03}", "split": "test" if item["group"] in TEST else "dev", "type": item.pop("type"),
                        "expected_status": "", **item, "evidence": evidence})
        records[-1]["expected_status"] = STATUS.get(records[-1]["type"], "answered")
    with open(ROOT / "eval/questions.jsonl", "w", encoding="utf-8", newline="\n") as f:
        f.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in records)
    write_csv("questions.csv", ["id", "split", "type", "expected_status", "question", "reference_answer", "evidence"],
              [[r["id"], r["split"], r["type"], r["expected_status"], r["question"], r["reference_answer"],
                "; ".join(f"{e['doc']} > {e['section']}" + (f" (p. {e['page']})" if e["page"] else "") for e in r["evidence"])]
               for r in records])

    data = {
        "conflicts": [{"id": k, "type": kind, "topic": topic, "sides": [
            {"value": v, **locate(a, quote), **meta(a)} for a, v, quote in sides]}
            for k, (_, kind, topic, sides) in CONFLICTS.items()],
        "look_alikes": [{"id": k, "topic": topic, "why_not": why, "sides": [
            {**locate(a, quote), **meta(a)} for a, quote in sides]} for k, (topic, why, sides) in LOOK_ALIKES.items()],
    }
    (ROOT / "eval/conflicts.json").write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n",
                                             encoding="utf-8", newline="\n")
    write_csv("documents.csv", ["file", "title", "version", "date", "environment"],
              [[d[0], (ROOT / "source" / (d[0].rsplit(".", 1)[0] + ".md")).read_text(encoding="utf-8").splitlines()[0][2:], *d[1:]]
               for d in DOCS.values()])
    print(f"wrote {len(records)} questions, {len(CONFLICTS)} conflicts, {len(LOOK_ALIKES)} look-alikes")
