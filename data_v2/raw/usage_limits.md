# Usage Limits

Version: 2.0 | Effective: 2026-03-01 | Environment: Production

These limits apply to production workspaces. Staging workspaces have their own guide. Limits protect the service for all customers and are the same in every country.

## Overview

The table lists the limits that customers ask about most often.

| Limit | Value |
|---|---|
| Attachments per ticket | 10 |
| Custom fields | 40 |
| Personal views per user | 25 |
| IP allowlist entries | 200 |

## Storage and files

### Storage by plan

Storage is shared by everyone in the workspace.

| Plan | Total storage |
|---|---|
| Starter | 5 GB |
| Team | 100 GB |
| Enterprise | 1 TB |

An email is sent to the Owner when a workspace reaches 80% of its storage. At 100%, people can still reply to tickets but cannot add files. Extra storage is described in the Billing Policy.

### File uploads

The maximum upload size is 50 MB per file. A ticket can hold up to 20 attachments. Files that are uploaded through the API follow the same rules as files that are added in the browser.

### What counts towards storage

Attachments, exports that have not expired and items in the trash count towards the limit. The text of tickets and comments does not. To free space, sort Admin > Storage by size and delete large files that are no longer needed. The space becomes available when the files leave the trash.

## API limits

### API rate limit

The API accepts up to 600 requests per minute for each workspace. Requests above the limit are rejected with error ND-429 until the next minute begins. All API keys of a workspace share the same allowance.

### API access by plan

The API is available on the Team and Enterprise plans. The Starter plan has no API access. A workspace can have up to 30 active API keys.

## Automation limits

### Automation rules

A Team workspace can have up to 50 active automation rules. An Enterprise workspace can have up to 500. The Starter plan does not include automation. Rules that are turned off are not counted.

### Rule loops

A ticket can trigger at most 10 rules in a row. NimbusDesk then stops and adds a note to the ticket. This prevents two rules from changing the same field again and again.

## Email limits

### Outgoing email

A Team workspace can send 5,000 emails per day and an Enterprise workspace 50,000. The Starter plan can send 200. Notifications to colleagues are not counted. When the limit is reached, messages wait in a queue and are sent the next day.

## Asking for a higher limit

Enterprise customers can ask for more automation rules or a larger email allowance. Write to support with the reason and the expected volume. Requests are answered within 5 business days. The upload size cannot be raised for a single customer.
