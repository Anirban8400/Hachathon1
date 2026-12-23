# Single Sign-On Setup Guide

Version: 2.0 | Effective: 2026-03-01

Single sign-on (SSO) lets people open NimbusDesk with their company account instead of a separate password. This guide is for the administrator who connects the identity provider.

## Before you start

### Requirements

- SSO is available only on the Enterprise plan.
- You need the Owner or Admin role in NimbusDesk.
- Your identity provider must support SAML 2.0. OpenID Connect is not supported.
- You need permission to create an application in the identity provider.

### Plan the change

Choose a quiet time, because people may need to sign in again. Tell your colleagues which button to use. Keep one Owner account with a password that you have tested, so that you can return to the settings if something goes wrong.

## Set up SAML

### Connect your identity provider

1. In NimbusDesk, open Settings > Security > Single sign-on.
2. Copy the ACS URL and the Entity ID.
3. Create a SAML application in your identity provider and paste both values.
4. Download the metadata XML file from your identity provider.
5. Upload the file to NimbusDesk and select **Test connection**.
6. When the test succeeds, select **Turn on SSO**.

### Attribute mapping

The SAML NameID must contain the user's work email address. NimbusDesk uses it to match the person to an existing account.

| SAML attribute | NimbusDesk field | Required |
|---|---|---|
| NameID | Email | Yes |
| firstName | First name | No |
| lastName | Last name | No |
| groups | Groups | No |

If a person's email address changes in the identity provider, change it in NimbusDesk on the same day. Otherwise the next sign-in creates a second account.

### Signing and certificates

NimbusDesk accepts assertions that are signed with SHA-256. Assertions signed with SHA-1 are refused. When your identity provider issues a new certificate, upload the new metadata file before the old certificate expires. Two certificates can be active at the same time.

## After setup

### Enforcing SSO

When **Require SSO** is on, Members can no longer sign in with a password. Owners keep password sign-in as an emergency route in case the identity provider is down. Admins must use SSO in the same way as Members.

### New users

A person who signs in through SSO for the first time gets an account automatically, with the Member role. An administrator can change the role afterwards. To stop automatic accounts, turn off **Create users on first sign-in**.

### Removing access

Blocking a person in the identity provider stops new sign-ins, but an open session continues until it ends. For immediate removal, also deactivate the account in Admin > Users.

## Common errors

| Message | Cause | Solution |
|---|---|---|
| Audience does not match | Wrong Entity ID | Copy the Entity ID again |
| Signature is not valid | Old certificate | Upload the current metadata file |
| No email in response | NameID is not mapped | Map NameID to the work email address |
| Response has expired | Clocks differ | Correct the time on the identity provider |

## Turning SSO off

Open Settings > Security > Single sign-on and select **Turn off SSO**. People who never had a password receive an email that asks them to create one. Their tickets, groups and roles do not change.
