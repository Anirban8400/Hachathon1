# NIMBUSDESK RELEASE NOTES

Version: 2.0 | Released: 2026-03-01 | Environment: Production

## SUMMARY

Version 2.0 is a major release with new sign-in security, single sign-on and automation. Workspaces were updated between 1 March and 14 March 2026. Read the section IMPORTANT CHANGES before you tell your colleagues about the update.

## WHAT'S NEW

- Multi-factor authentication with an authenticator app or a hardware security key.
- Single sign-on through SAML 2.0 on the Enterprise plan.
- Automation rules that assign, label and close tickets.
- A staging workspace for Enterprise customers.
- An IP allowlist that limits access to networks you name.
- A trash for deleted tickets and files.

## IMPORTANT CHANGES

- Account lockout is stricter than before. See the Account Access Guide for the current rule.
- Passwords now expire. The first reminder is shown 7 days before the date.
- Version 1 of the API was switched off on 1 March 2026. Programs must use version 2.
- The Reports page replaces the old Statistics page. Saved statistics were not moved.

## FIXED

- Replies sent from a phone no longer lose their formatting.
- The customer list now sorts names with accents correctly.
- Large tickets with more than 300 comments open without an error.
- Email signatures with images are no longer added as attachments.

## KNOWN ISSUES

- The ticket list does not refresh by itself after a merge. Reload the page.
- Reports for periods of more than 6 months can take up to a minute to load.
- In Firefox, the date picker opens behind the ticket window. Enter the date by hand until this is fixed.
