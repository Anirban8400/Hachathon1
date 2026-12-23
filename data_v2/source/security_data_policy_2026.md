# NimbusDesk Security and Data Policy

Policy year: 2026 | Effective: 2026-05-01

This policy describes how NimbusDesk protects customer data and what customers must do to keep their workspaces safe. It applies to every plan. It is written for security officers, auditors and workspace Owners.

## Responsibilities

### What NimbusDesk does

NimbusDesk operates the service, applies security updates, monitors for attacks and keeps backups. Staff can open a customer workspace only when the customer has asked for help and an Owner has approved the request. Approval lasts 48 hours and can be withdrawn at any time in Settings > Security > Support access.

### What customers do

Customers decide who may use the workspace, which role each person has and what data is entered. Customers are also responsible for the security of their own devices, for revoking API keys that are no longer needed and for removing people who have left the company.

## Access protection

### Multi-factor authentication

Multi-factor authentication is mandatory for every user, including Members. Accounts without a registered verification method can sign in only to complete the setup.

Text messages are not accepted as a verification method, because phone numbers can be taken over. People who sign in through SSO meet this requirement when their identity provider asks for a second step.

### Administrator access

Administrators should use their elevated role only when they need it. NimbusDesk recommends a separate Member account for daily work. Every action that changes a setting is recorded with the name of the administrator.

### Session protection

Session cookies are bound to the browser in which they were created and cannot be copied to another device. Changing a password ends every other session of the same account.

## Encryption

### Data in transit

All connections to NimbusDesk use TLS 1.2 or higher. Requests that use an older protocol are refused. The same rule applies to webhooks, so the receiving system must also support TLS 1.2.

### Data at rest

Tickets, attachments, audit logs and backups are encrypted with AES-256. Encryption keys are changed once a year. Customer-managed keys are not offered.

## Retention and deletion

### Audit records

Audit log entries are kept for 180 days and are then deleted automatically. Customers who need a longer history should export the log regularly from Admin > Audit log.

### Trash

Deleted tickets and files remain recoverable from the trash for 720 hours. When this period ends, they are removed from the live system.

### Backups

A full backup is made every day. Backups are kept for 35 days. An item that was removed from the trash can therefore remain inside a backup for a short time, but individual items are not restored from backups on request.

### Closing a workspace

When a workspace is closed, its data stays available to the Owner for export for 14 days. All customer data is deleted within 60 days after the workspace is closed. NimbusDesk sends a written confirmation of deletion when an Owner asks for it.

| Type of data | Kept for | What happens next |
|---|---|---|
| Daily backup | 35 days | Overwritten |
| Data of a closed workspace | 60 days at most | Deleted |
| Billing records | 7 years | Deleted |

Billing records are kept longer because tax rules require it.

## Incidents

### How incidents are reported to customers

NimbusDesk notifies affected Owners within 72 hours after confirming a breach of customer data. The notice describes what happened, which data is affected and what the customer should do. Updates follow until the incident is closed.

### How customers report a problem

Report a suspected vulnerability or a compromised account to security@nimbusdesk.example. Do not include passwords or customer data in the message. NimbusDesk confirms receipt within one business day.

If you believe that an account has been taken over, act in this order.

1. Deactivate the account in Admin > Users.
2. Revoke the API keys that the person created.
3. Review the audit log for changes made since the last known good sign-in.
4. Write to the security address and include the workspace address.

## Testing and review

### Vulnerability testing

An independent company tests the service once a year. Owners on the Enterprise plan can ask for a summary of the latest report. Customers may test their own workspace only after written approval, and load tests are not permitted.

### Review of this policy

This policy is reviewed every year. Owners receive an email at least 30 days before a material change takes effect.

## Personal data

### Requests from individuals

A person may ask to see or delete the personal data that a customer stores about them. The customer handles the request. An Owner can export the tickets linked to one email address in Settings > Data > Personal data and can replace that person's details with Former user.

### Data that should not be stored

Do not enter payment card numbers, passwords or medical records in tickets. NimbusDesk hides sequences that look like card numbers, but the filter is not a guarantee. If sensitive data was entered by mistake, edit the ticket and then contact support to remove the earlier revision.
