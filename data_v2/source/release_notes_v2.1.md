# NIMBUSDESK RELEASE NOTES

Version: 2.1 | Released: 2026-06-20 | Environment: Production

## SUMMARY

Version 2.1 improves file handling, auditing and API security. No action is needed to receive the update. Workspaces are updated automatically between 20 June and 27 June 2026.

## WHAT'S NEW

- Larger files: the maximum upload size is now 100 MB per file.
- Longer audit history: on the Enterprise plan, audit log entries are now kept for 730 days. Other plans are not affected by this change.
- Certificate reminders: Owners receive an email 14 days before a SAML certificate expires.
- Saved filters: ticket filters can be saved and shared with the workspace.
- Dark theme: choose it in Profile > Appearance.

## IMPORTANT CHANGES

- The API keys page has moved from Settings > Developer to Admin > Integrations. Webhooks stay where they were.
- New API keys can be valid for at most 90 days. Existing keys keep the expiry date they already have.

## FIXED

- CSV exports no longer lose line breaks in ticket descriptions.
- The audit log now loads correctly in Safari.
- Webhook test messages now include the workspace name.
- The date picker in Firefox opens in front of the ticket window again.

## DEPRECATED

- API keys created without an expiry date will stop working on 31 December 2026. Replace them on the API keys page before that day.
- The old ticket editor will be removed in the next major release. Until then, you can switch back to it in Profile > Appearance.

## KNOWN ISSUES

- Saved filters may take up to 5 minutes to appear for other people.
- The ticket list can scroll to the top after a bulk edit.
- In the dark theme, internal notes are hard to tell apart from replies. Check the label above the text box before you send.
