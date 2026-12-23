# NIMBUSDESK ERROR CODE REFERENCE

Version: 2.0 | Effective: 2026-03-01

## HOW TO USE THIS LIST

Every error message ends with a code that starts with ND. Find the code below to see the cause and the recommended action. The same codes are used in the browser and in the API. A message without an ND code usually comes from the browser or the network.

## ACCESS ERRORS

### ND-401 Not signed in

Cause: The session has ended, or the API key is missing, expired or invalid.

Action: Sign in again, or check the API key.

### ND-403 Permission denied

Cause: Your role does not allow this action.

Action: Ask an administrator to review your role in Admin > Users.

### ND-407 Network not allowed

Cause: The IP allowlist does not contain your network address.

Action: Connect through the company network or ask an administrator to add the address.

### ND-423 Account locked

Cause: There were too many failed sign-in attempts.

Action: Wait for the lock to end or contact an administrator.

## REQUEST ERRORS

### ND-404 Item not found

Cause: The ticket or file was deleted, or the address is wrong.

Action: Check the trash or ask the person who shared the link.

### ND-409 Edit conflict

Cause: Another person saved the same ticket while you were editing it.

Action: Copy your text, reload the ticket and enter the change again.

### ND-413 File too large

Cause: The file is larger than the maximum upload size.

Action: Compress the file or split it into parts.

### ND-415 File type blocked

Cause: The file is a program or script that NimbusDesk does not accept.

Action: Send the file in another way, or share a link to it.

### ND-429 Too many requests

Cause: The workspace went over its API rate limit.

Action: Wait until the next minute begins and then retry.

## BILLING ERRORS

### ND-402 Workspace is read-only

Cause: An invoice is overdue.

Action: Ask the Owner to pay the open invoice in Settings > Billing.

### ND-451 Plan limit reached

Cause: The workspace uses everything that its plan includes, such as storage or automation rules.

Action: Remove items that are no longer needed or move to a higher plan.

## SERVICE ERRORS

### ND-500 Unexpected error

Cause: Something failed inside NimbusDesk.

Action: Retry once. If it fails again, send the request ID to support.

### ND-503 Service unavailable

Cause: Maintenance is in progress.

Action: Try again in a few minutes.
