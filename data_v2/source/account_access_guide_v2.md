# NimbusDesk Account Access Guide

Version: 2.0 | Effective: 2026-03-01

This guide explains how people sign in to NimbusDesk 2.0, how accounts are protected, and what each role can do. Release 2.0 adds multi-factor authentication, password expiry and single sign-on. It is written for workspace administrators and for employees who manage their own profile.

## Getting an account

### Invitations

Every person needs an invitation unless the workspace uses single sign-on. An Owner or Admin opens Admin > Users, selects Invite, enters one or more work email addresses and chooses a role. NimbusDesk then sends a message with a link to create a password.

An invitation can be accepted for 7 days. After that, the administrator must send a new one. Administrators can see invitations that have not been accepted under Admin > Users > Pending and can cancel them there.

### Creating a profile

The first time a person signs in, NimbusDesk asks for a display name, a job title and a preferred language. Only the display name is required. People whose role requires multi-factor authentication must also register a verification method before they reach the workspace.

## Signing in

### Standard sign-in

Go to your workspace address and enter your work email address and password. If your company uses single sign-on, select Continue with SSO instead. You are then sent to your company's own sign-in page.

You can stay signed in on a personal computer by selecting Remember this device. Do not use this option on a shared computer. To sign out everywhere, open Profile > Devices and select Sign out all devices.

### Signing in on a new device

When NimbusDesk sees a device for the first time, it sends an email with the browser, the approximate time and the network address. If you do not recognise the sign-in, select This was not me in the message. NimbusDesk then ends every open session and asks you to choose a new password.

### Supported browsers

NimbusDesk 2.0 works in the current and previous major releases of Chrome, Edge, Firefox and Safari. Cookies must be allowed for the workspace address.

## Sign-in security

### Password rules

Passwords must contain at least 12 characters. A password must include a letter and a number, and it cannot match any of your last 5 passwords. NimbusDesk also rejects passwords that appear in public lists of leaked passwords.

### Password expiry

User passwords expire every 90 days. Administrator passwords expire every 60 days because administrators can change security settings for the whole workspace. Owners follow the same schedule as administrators.

NimbusDesk shows a reminder 7 days before a password expires. If the password runs out while you are working, your current session continues, but you must choose a new password the next time you sign in. People who sign in only through SSO are not affected.

### Resetting a password

Select Forgot password on the sign-in page and enter your work email address. The reset link in the email is valid for 30 minutes. NimbusDesk shows the same confirmation whether or not the address belongs to an account, so that nobody can use the page to find out who has one.

### Account lockout

An account is locked after 3 consecutive failed sign-in attempts. It unlocks automatically after 30 minutes, or an administrator can unlock it from Admin > Users. A successful sign-in sets the failed attempt counter back to zero.

Failed attempts are counted per account, not per device. An incorrect verification code counts as a failed attempt in the same way as an incorrect password. Failed attempts at your company's SSO page are not counted by NimbusDesk.

### Multi-factor authentication

Multi-factor authentication (MFA) is mandatory for Owners and Admins and optional for Members. Setup instructions are in the Password and MFA FAQ.

An Owner can see who has registered a verification method in the MFA column of Admin > Users. A person whose role changes from Member to Admin is asked to register a method at the next sign-in.

## Roles and permissions

### Built-in roles

Every person in a workspace has one role. The role decides which pages and actions are available. Custom roles are not supported.

| Permission | Owner | Admin | Member |
|---|---|---|---|
| View and reply to tickets | Yes | Yes | Yes |
| Manage users | Yes | Yes | No |
| Change workspace settings | Yes | Yes | No |
| Set up single sign-on | Yes | Yes | No |
| Manage billing | Yes | No | No |
| Export workspace data | Yes | No | No |
| Delete the workspace | Yes | No | No |

### Billing access

Only the Owner role can open the billing pages. An Admin who needs an invoice must ask the Owner to download it.

### Changing a role

1. Open Admin > Users.
2. Select the person whose role you want to change.
3. Choose the new role and select Save.

The new role applies the next time the person loads a page. Every role change is recorded in the audit log with the name of the person who made it.

### Transferring ownership

Only an existing Owner can make another person an Owner. Open Admin > Users, select the person and choose Make Owner. NimbusDesk asks for a verification code before it completes the change. A workspace must always have at least one Owner.

## Leaving the workspace

### Deactivating a user

Open Admin > Users, select the person and choose Deactivate. A deactivated user can no longer sign in, but the tickets and files they created remain in the workspace. API keys created by that person keep working until an administrator revokes them, so review the keys as part of the leaving process.

### Reactivating a user

A deactivated user can be restored from the same page. Their earlier role is not restored, so they return as a Member. If they need more access, change the role after the account is active again.

### Deleting a user

A deleted profile cannot be restored. The person's name is replaced with Former user on every ticket and comment. Only an Owner can delete a user, and the user must be deactivated first.

## Checklist for administrators

Review access at least once a quarter. The following list covers the most common gaps.

- Remove invitations that nobody has accepted.
- Deactivate accounts of people who have left the company.
- Check that at least two people hold the Owner role, so that one absence does not block the workspace.
- Confirm that every Owner and Admin has registered a verification method.
- Revoke API keys that belong to deactivated users.
