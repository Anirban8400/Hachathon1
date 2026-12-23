# API Developer Guide

Version: 2.1 | Effective: 2026-06-20

This guide explains how to connect your own programs to NimbusDesk. The API uses HTTPS and returns JSON. Rate limits are listed in Usage Limits for production and in the Staging Environment Guide for staging.

## Getting started

### Create an API key

Create API keys in Admin > Integrations > API keys. You need the Owner or Admin role. Choose a name that describes the integration, select an expiry date and copy the key. NimbusDesk shows it only once.

New API keys can be valid for at most 90 days. Plan how your program receives a new key before the old one ends. Two keys can be active at the same time, so you can change them without an interruption.

### Send your first request

Add the key to the `Authorization` header of every request. Keys in the address of a request are refused, because addresses are often stored in log files.

```
GET https://yourcompany.nimbusdesk.example/api/v2/tickets
Authorization: Bearer YOUR_KEY
```

A successful request returns status 200 and a list of tickets. If you receive ND-401, check that the word Bearer is present and that there is one space before the key.

### Permissions

A key has the same permissions as the role of the person who created it. You can reduce them by selecting **Read only** when you create the key. A read-only key cannot create, change or delete anything.

## Working with data

### Pagination

A list returns 25 items per page unless you ask for more. Use the parameter `per_page` to receive up to 100. The response contains a `next` address while more pages are available. Follow that address instead of building your own.

### Dates and times

All times are in UTC and use the ISO 8601 format, for example 2026-06-20T14:30:00Z. Convert them in your own program if you want to show local time.

### Avoiding duplicate tickets

Send an `Idempotency-Key` header when you create a ticket. If the connection fails and you send the same key again within 24 hours, NimbusDesk returns the first ticket and does not create a second one.

### Uploading files

Upload the file first and then add its ID to a comment. An uploaded file that is not linked to a ticket is removed after 1 hour.

## Webhooks

### Events

A webhook can report that a ticket was created, updated, solved or deleted, and that a comment was added. Select only the events you need. Each delivery has a unique event ID.

### Checking the signature

NimbusDesk signs every delivery with HMAC-SHA256 and places the result in the header `X-Nimbus-Signature`. Calculate the same value with your webhook secret and compare the two. Reject the request if they differ.

### Retries

If your system does not confirm a delivery, NimbusDesk tries 8 times in total before the delivery is marked as failed. The waiting time grows after each attempt. The same event can arrive twice, so use the event ID to ignore duplicates.

## Handling errors

### Which requests to repeat

Repeat a request after ND-429 or ND-503. Wait for the number of seconds in the `Retry-After` header. Do not repeat a request after ND-401, ND-403 or ND-404, because the result will be the same.

### Request IDs

Every response has an `X-Request-ID` header. Store it in your log files. Support can use it to find a request for 14 days.

## Changes between API versions

The address contains the major version, for example v2. NimbusDesk may add new fields to a response at any time, so your program should ignore fields it does not know. A field is removed only in a new major version. The old version keeps working for at least 12 months after a new one is released.
