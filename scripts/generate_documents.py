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

# DOCUMENT 1
content["account_access_v1.pdf"] = f"""
## Account suspension

NimbusDesk protects employee accounts against repeated
unsuccessful authentication attempts.

An account is temporarily suspended after {f(1)}.

Access is automatically restored after {f(2)}.

## User roles

The following permission applies to viewers.

| Role | Permission |
|---|---|
| Viewer | {f(3)} |
"""

# DOCUMENT 2
content["account_access_v2.pdf"] = f"""
## Sign-in security

### Account lockout

NimbusDesk temporarily locks a local account after
{f(4)} during authentication.

The account automatically unlocks after {f(5)}.

### Manual account recovery

An administrator can restore access using this procedure.

1. Open the administration console.
2. Navigate to {f(6)}.
3. Unlock the affected account.

## User roles

| Activity | Required permission |
|---|---|
| Publish articles | {f(7)} |
| Assign user roles | {f(8)} |
"""

# DOCUMENT 3
content["password_mfa_faq.html"] = f"""
## Password expiry

### When should employees change their passwords?

Regular local user passwords expire after {f(9)}.

Local administrator passwords expire after {f(10)}.

## Forgotten passwords

### How long is a password reset link valid?

A password recovery link remains valid for {f(11)}.

## Recovery codes

### How many backup codes are provided?

During MFA enrollment, users receive {f(12)}.

Each recovery code permits {f(13)}.
"""

# DOCUMENT 4
content["configuration_manual.pdf"] = f"""
## Security

### Sessions

The default idle session timeout for the NimbusDesk
web console is {f(14)}.

Administrators can locate session configuration under
{f(15)}.

## Regional settings

New workspaces use {f(16)} as their default time zone.

## Notifications

Subscribed users receive their weekly digest on
{f(17)}.
"""

# DOCUMENT 5
content["sso_setup.md"] = f"""
## Prerequisites

Configuring enterprise single sign-on requires
the {f(18)} role.

NimbusDesk supports the {f(19)} federation protocol.

## Connect the identity provider

1. Open the single sign-on configuration.
2. Import the identity provider metadata in {f(20)} format.
3. Map the NameID attribute to the {f(21)}.

## Verify the connection

Before enforcing single sign-on, complete this step.

{f(22)}.
"""

# DOCUMENT 6
content["billing_policy_2026.pdf"] = f"""
## Refunds

Customers with annual subscriptions may submit a
refund request within {f(23)}.

Approved refunds are returned to the
{f(26).lower()}.

## Invoices

### Downloading an invoice

Billing administrators can download an invoice
through {f(24)}.

### Payment terms

Invoiced accounts must complete payment within
{f(25)}.
"""

# DOCUMENT 7
content["billing_faq.html"] = f"""
## Can I get a refund?

Customers purchasing annual subscriptions may request
a refund within {f(27)}.

## Where are receipts sent?

Card payment receipts are delivered to the
{f(28).lower()}.

## When is my card charged?

The renewal frequency depends on your subscription.

| Subscription | Renewal |
|---|---|
| Monthly subscription | {f(29)} |
| Annual subscription | {f(30)} |
"""

# DOCUMENT 8
content["usage_limits.md"] = f"""
## API quotas

Production workspaces support {f(31)}.

Requests exceeding this quota receive an {f(35)}
response.

## File uploads

The maximum permitted size for an individual
production file upload is {f(32)}.

## Storage by plan

Storage capacity depends on the selected plan.

| Plan | Workspace storage |
|---|---|
| Starter | {f(33)} |
| Pro | {f(34)} |
"""

# DOCUMENT 9
content["staging_guide.md"] = f"""
## API testing

The NimbusDesk staging environment permits
{f(36)}.

This quota applies specifically to staging workspaces.

## Test data

Staging workspaces reset every {f(37)}.

The permitted test data policy is
{f(38).lower()}.

## Email testing

Outbound messages generated in staging are
redirected to a {f(39).lower()}.
"""

# DOCUMENT 10
content["release_notes_v2.1.txt"] = f"""
## File uploads

The maximum individual file upload size for
production workspaces has increased to {f(40)}.

## Exports

Audit logs now support export in {f(41)} format.

## Bug fixes

The following issue affecting annual subscriptions
has been resolved.

- {f(42)}
"""

# DOCUMENT 11
content["troubleshooting.html"] = f"""
## Unexpected sign-outs

If the NimbusDesk web console signs you out
automatically, check the session inactivity period.

The default idle timeout is {f(43)}.

## Missing reset email

If a password recovery message has not arrived,
follow this initial troubleshooting step.

- {f(44)}.

## Sign-in loop

For repeated redirects during SSO authentication,
perform the following check.

- {f(45)}.

## Throttled requests

If production API requests become throttled,
follow this retry guidance.

- {f(46)}.
"""

# DOCUMENT 12
content["error_codes.txt"] = f"""
## ND-403

Meaning: {f(47)}.

Recommended action: {f(48)}.

## ND-413

Meaning: {f(49)}.

## ND-429

Meaning: {f(50)}.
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

    header = f"# NimbusDesk — {title}\n\n"

    if version:
        header += f"Version: {version}\n\n"

    if date:
        header += f"Effective date: {date}\n\n"

    body = dedent(content[filename]).strip()

    final_text = header + body + "\n"

    output = source / Path(filename).with_suffix(".md")

    output.write_text(final_text, encoding="utf-8")

    print(f"Created: {output.name}")

print("\nSUCCESS: All 12 Markdown documents generated.")