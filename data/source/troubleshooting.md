# NimbusDesk - Troubleshooting Guide

Version: v2.0

Effective date: 2026-03-01

## Unexpected sign-outs

The web console signs users out when a session is inactive.

The default idle timeout for the NimbusDesk web console is 60 minutes.

## Missing reset email

If a password reset email for a local account does not arrive, first inspect the spam folder.

## Sign-in loop

If SSO users are redirected in a sign-in loop, first compare NameID with the work email.

## Throttled requests

If production API requests are throttled, wait for the Retry-After interval before retrying.
