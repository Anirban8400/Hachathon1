from pathlib import Path
import pandas as pd
from textwrap import dedent

source = Path("data/source")
source.mkdir(parents=True, exist_ok=True)

facts = pd.read_csv(
    "data/metadata/facts.csv",
    keep_default_na=False
)

documents = pd.read_csv(
    "data/metadata/documents.csv",
    keep_default_na=False
)

# Retrieve values from master fact sheet
values = dict(zip(facts.fact_id, facts.value))

def f(number):
    return values[f"F{number:03d}"]


content = {}

# Rules for the text below:
# - one complete sentence per fact, naming its scope (production, staging, plan, role),
#   so a retrieved sentence can be understood and cited on its own
# - headings must match the "section" column of facts.csv ("A > B" is "## A" then "### B"),
#   so citations point at the right place. build_docs.py checks this.
# - no tables in the PDFs: extracted PDF text loses the row boundaries

# DOCUMENT 1
content["account_access_v1.pdf"] = f"""
## Account suspension

NimbusDesk protects accounts against repeated unsuccessful sign-in attempts.

A local account is suspended after {f(1)} to sign in.

Access to a suspended account is restored automatically after {f(2)}.

## User roles

Users with the Viewer role can do the following: {f(3).lower()}.
"""

# DOCUMENT 2
content["account_access_v2.pdf"] = f"""
## Sign-in security

### Account lockout

NimbusDesk locks a local account after {f(4)} to sign in.

A locked account unlocks automatically after {f(5)}.

An administrator can unlock an account earlier from {f(6)}.

## User roles

Role required to publish articles: {f(7).lower()}.

Role required to assign user roles: {f(8).lower()}.
"""

# DOCUMENT 3
content["password_mfa_faq.html"] = f"""
## Password expiry

Passwords of non-admin local users expire after {f(9)}.

Passwords of local administrators expire after {f(10)}.

## Forgotten passwords

A password reset link for a local account is valid for {f(11)}.

## Recovery codes

Users receive {f(12)} for account recovery when they enroll in multi-factor authentication (MFA).

Each MFA recovery code is valid for {f(13)}.
"""

# DOCUMENT 4
content["configuration_manual.pdf"] = f"""
## Security

### Sessions

The default idle timeout for the NimbusDesk web console is {f(14)}.

Administrators can change the session timeout under {f(15)}.

## Regional settings

New workspaces use {f(16)} as their default time zone.

## Notifications

Subscribed users receive the weekly digest every {f(17)}.
"""

# DOCUMENT 5
content["sso_setup.md"] = f"""
## Prerequisites

Setting up single sign-on (SSO) requires the {f(18)} role.

NimbusDesk SSO uses the {f(19)} federation protocol.

## Connect the identity provider

1. Open the single sign-on configuration.
2. Import the identity provider metadata file in {f(20)} format.
3. Map the NameID attribute to the {f(21).lower()}.

## Verify the connection

Before enforcing SSO for all users, {f(22)[0].lower() + f(22)[1:]}.
"""

# DOCUMENT 6
content["billing_policy_2026.pdf"] = f"""
## Refunds

Customers with annual subscriptions may request a refund within {f(23)}.

Approved refunds are returned to the {f(26).lower()}.

## Invoices

Billing administrators can download an invoice from {f(24)}.

Invoiced accounts must pay each invoice within {f(25)}.
"""

# DOCUMENT 7
content["billing_faq.html"] = f"""
## Can I get a refund?

Customers with annual subscriptions can request a refund within {f(27)}.

## Where are receipts sent?

Receipts for card payments are sent to the {f(28).lower()}.

## When is my card charged?

The renewal interval depends on your subscription.

| Subscription | Card charged |
|---|---|
| Monthly subscription | {f(29)} |
| Annual subscription | {f(30)} |
"""

# DOCUMENT 8
content["usage_limits.md"] = f"""
## API quotas

The API request limit for production workspaces is {f(31)}.

Production requests above this limit receive an {f(35)} response.

## File uploads

The maximum file size for a single production upload is {f(32)}.

## Storage by plan

Workspace storage depends on the selected plan.

| Plan | Workspace storage |
|---|---|
| Starter plan | {f(33)} |
| Pro plan | {f(34)} |
"""

# DOCUMENT 9
content["staging_guide.md"] = f"""
## API testing

The API request limit for staging workspaces is {f(36)}.

## Test data

Staging workspaces are reset every {f(37)}.

Test data rule for staging: {f(38).lower()}.

## Email testing

Outbound email sent from staging is redirected to a {f(39).lower()}.
"""

# DOCUMENT 10
content["release_notes_v2.1.txt"] = f"""
## File uploads

The maximum file size for a single production upload has increased to {f(40)}.

## Exports

Audit logs can now be exported in {f(41)} format.

## Bug fixes

Fixed for annual subscriptions: {f(42).lower()}.
"""

# DOCUMENT 11
content["troubleshooting.html"] = f"""
## Unexpected sign-outs

The web console signs users out when a session is inactive.

The default idle timeout for the NimbusDesk web console is {f(43)}.

## Missing reset email

If a password reset email for a local account does not arrive, first {f(44)[0].lower() + f(44)[1:]}.

## Sign-in loop

If SSO users are redirected in a sign-in loop, first {f(45)[0].lower() + f(45)[1:]}.

## Throttled requests

If production API requests are throttled, {f(46)[0].lower() + f(46)[1:]} before retrying.
"""

# DOCUMENT 12
content["error_codes.txt"] = f"""
## ND-403

Error ND-403 means: {f(47).lower()}.

Recommended action for ND-403: {f(48)[0].lower() + f(48)[1:]}.

## ND-413

Error ND-413 means: {f(49)[0].lower() + f(49)[1:]}.

## ND-429

Error ND-429 means: {f(50)}.
"""

# Validate document inventory
assert len(content) == 12
assert len(values) == 50
assert set(content) == set(documents["document"])

# Generate Markdown files
for _, row in documents.iterrows():

    filename = row["document"]
    title = row["title"]
    version = row["version"]
    date = row["date"]

    header = f"# NimbusDesk - {title}\n\n"

    if version:
        header += f"Version: {version}\n\n"

    if date:
        header += f"Effective date: {date}\n\n"

    body = dedent(content[filename]).strip()

    final_text = header + body + "\n"

    output = source / Path(filename).with_suffix(".md")

    output.write_text(final_text, encoding="utf-8", newline="\n")

    print(f"Created: {output.name}")

print("\nSUCCESS: All 12 Markdown documents generated.")
