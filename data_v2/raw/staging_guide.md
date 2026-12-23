# Staging Environment Guide

Version: 2.0 | Effective: 2026-03-01 | Environment: Staging

Use the staging environment to try integrations and settings before you change your production workspace.

## About staging

### Who can use it

Staging is included with the Enterprise plan. Each Enterprise customer gets one staging workspace. An Owner turns it on in Settings > Data > Staging, and it is ready after about 15 minutes.

### Address and accounts

The staging address is the production address with the word staging in front of it. Users are copied once, when the workspace is created. Later changes to users in production are not copied, so a new colleague needs a separate invitation.

### Differences from production

Staging runs the same features as production, but it is smaller and is not meant for real customer data. It does not send email. Messages are listed in Admin > Outbox instead. Staging is not covered by support response times.

## Limits and resets

### API rate limit

The API accepts up to 100 requests per minute for each workspace. Load tests are not allowed. A script that runs well in staging may still need changes before it handles production volumes.

### Storage

A staging workspace has 2 GB of storage. The upload size per file is the same as in production.

### Weekly reset

All staging data is erased every Sunday at 02:00 UTC. Tickets, comments and files are removed. Settings, users and API keys are kept. Export anything you want to keep before the reset.

## Testing safely

### Use invented data

Do not copy real customer names or messages to staging. Use the button Create sample tickets in Admin > Staging tools to add 100 invented tickets.

### Testing webhooks

Webhooks in staging must point to a test system. NimbusDesk adds the header X-Nimbus-Environment with the value staging to every delivery, so the receiving system can recognise test events.

### Testing single sign-on

Staging needs its own SAML application in your identity provider, because the ACS URL is different. Do not reuse the production application.

## Moving changes to production

### Copying settings

1. In staging, open Settings > Data > Export settings.
2. Save the JSON file.
3. In production, open Settings > Data > Import settings and select the file.
4. Review the list of changes and select **Apply**.

The file contains ticket fields, automation rules and notification defaults. It does not contain users, API keys or billing details. Those must be set up by hand in production.

### Undoing an import

Open Settings > Data > Import history and select **Undo** next to the import. This is possible for 7 days, and only if nobody has changed the same settings in the meantime.
