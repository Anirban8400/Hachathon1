# NimbusDesk Account Access Guide

Version: 1.0 | Effective: 2025-01-15

This guide explains how people sign in to NimbusDesk 1.0, how accounts are protected, and what each role can do. It is written for workspace administrators and for employees who manage their own profile. It applies to workspaces that still run release 1.0.

## Getting an account

### Invitations

Every person needs an invitation before they can sign in. An Owner or Admin opens Admin > Users, selects Invite, enters one or more work email addresses and chooses a role. NimbusDesk then sends a message with a link to create a password.

An invitation can be accepted for 7 days. After that, the administrator must send a new one. Inviting the same address twice does not create two accounts; the second invitation replaces the first.

### Creating a profile

The first time a person signs in, NimbusDesk asks for a display name, a job title and a preferred language. Only the display name is required. The profile can be changed later from the avatar menu in the top right corner.

Shared accounts are not recommended. When several people use one account, the ticket history cannot show who made a change, and one person's mistake can lock everyone out.

## Signing in

### Standard sign-in

Go to your workspace address, for example yourcompany.nimbusdesk.example, and enter your work email address and password. If you belong to more than one workspace, choose the workspace from the list that appears after you sign in.

You can stay signed in on a personal computer by selecting Remember this device. Do not use this option on a shared computer. To sign out everywhere, open Profile > Devices and select Sign out all devices.

### Supported browsers

NimbusDesk 1.0 works in the current and previous major releases of Chrome, Edge, Firefox and Safari. Cookies must be allowed for the workspace address. Private browsing windows work, but Remember this device has no effect in them.

## Sign-in security

### Password rules

Passwords must contain at least 12 characters. A password must include a letter and a number, and it cannot be the same as your email address. NimbusDesk rejects passwords that appear in public lists of leaked passwords.

### Account lockout

An account is locked after 5 consecutive failed sign-in attempts. It unlocks automatically after 30 minutes, or an administrator can unlock it from Admin > Users. A successful sign-in sets the failed attempt counter back to zero.

Failed attempts are counted per account, not per device. Trying the wrong password on a phone and then on a laptop adds to the same counter. Requesting a password reset does not clear the counter.

### Multi-factor authentication

Release 1.0 does not include multi-factor authentication. Workspaces that need a second verification step must upgrade to a later release.

## Roles and permissions

### Built-in roles

Every person in a workspace has one role. The role decides which pages and actions are available. Custom roles are not supported.

| Permission | Owner | Admin | Member |
|---|---|---|---|
| View and reply to tickets | Yes | Yes | Yes |
| Manage users | Yes | Yes | No |
| Change workspace settings | Yes | Yes | No |
| Manage billing | Yes | No | No |
| Delete the workspace | Yes | No | No |

A workspace must always have at least one Owner. NimbusDesk blocks any change that would remove the last one.

### Changing a role

1. Open Admin > Users.
2. Select the person whose role you want to change.
3. Choose the new role and select Save.

The new role applies the next time the person loads a page. They do not need to sign out.

### Transferring ownership

Only an existing Owner can make another person an Owner. Open Admin > Users, select the person and choose Make Owner. NimbusDesk asks for your password before it completes the change. Both people receive an email that confirms the transfer.

## Leaving the workspace

### Deactivating a user

Open Admin > Users, select the person and choose Deactivate. A deactivated user can no longer sign in, but the tickets and files they created remain in the workspace. Open tickets assigned to that person stay assigned until somebody changes them, so reassign the work before you deactivate the account.

### Deleting a user

Deleting is different from deactivating. A deleted profile cannot be restored. The person's name is replaced with Former user on every ticket and comment. Only an Owner can delete a user.

## Getting help with access

If you cannot sign in, first check that the workspace address is correct. A common mistake is to use the address of a former employer or of a test workspace. Next, check that your account has not been deactivated by asking an administrator.

Administrators who are locked out themselves can ask another administrator to unlock the account. If no administrator can sign in, the Owner should contact support through the help centre and include the workspace address.
