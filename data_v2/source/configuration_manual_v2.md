# NimbusDesk Configuration Manual

Version: 2.0 | Effective: 2026-03-01

This manual describes the workspace settings that administrators can change. Unless a section says otherwise, you need the Owner or Admin role to open these pages. Changes take effect immediately and are recorded in the audit log.

## General settings

### Time zone and language

Set the default time zone in Settings > General > Regional. The setting controls the times shown in reports and scheduled exports. Each person can override the default in their own profile.

The default language is chosen on the same page. Changing it does not translate content that people have already written. New users see the default language until they choose another one.

### Workspace name and logo

Change the workspace name and logo in Settings > General > Branding. A logo or profile picture can be up to 5 MB and must be a PNG or JPG image. Square images work best, because the logo is cropped to a square in the mobile browser layout.

Changing the workspace name does not change the workspace address. To change the address, the Owner must contact support. Old links stop working when the address changes.

### Business hours

Business hours decide when response targets are counted. Set them in Settings > General > Business hours. The default is Monday to Friday, 09:00 to 17:00 in the workspace time zone. Add public holidays on the same page so that tickets do not become overdue on days when nobody is working.

## Security settings

### Session timeout

By default, a session ends after 30 minutes of inactivity. The person must then sign in again. Unsaved ticket replies are kept as drafts.

To change the value, open Settings > Security > Sessions, enter a new number of minutes and select Save. The new value applies to sessions that start after the change.

### Maximum session length

A session never lasts longer than 12 hours, even when the person is active the whole time. This limit cannot be changed. It protects accounts on computers that are left open overnight.

### IP allowlist

An IP allowlist limits access to the networks you name. Open Settings > Security > IP allowlist and enter addresses or ranges. A workspace can store up to 200 entries. Add your own address before you turn the list on, or you will lose access to the workspace.

The allowlist applies to the web interface and to API requests. It does not apply to email that customers send to the workspace.

## Tickets and automation

### Ticket fields

Every ticket has a subject, a description, a priority and a status. Administrators can add up to 40 custom fields in Settings > Tickets > Fields. A custom field can be a text box, a number, a date or a list. Making a field required affects new tickets only.

### Automation rules

An automation rule has a trigger, optional conditions and one or more actions. For example, a rule can assign every ticket that contains the word invoice to the finance group. Create rules in Settings > Tickets > Automation.

Rules run from top to bottom. When two rules change the same field, the later rule wins. Drag a rule to change its position. The number of active rules depends on the plan and is listed in Usage Limits.

### Response targets

A response target is the time in which a ticket should receive its first reply. The default targets are 1 hour for urgent tickets, 4 hours for high priority, 8 hours for normal priority and 24 hours for low priority. These are goals for your own team. They are not a commitment from NimbusDesk to you.

## Notifications

### Email notifications

NimbusDesk sends email when a ticket is assigned, when someone is mentioned, and when a due date is near. Administrators choose the defaults in Settings > Notifications. People can change their own choices in Profile > Notifications.

All messages come from the address notify@nimbusdesk.example. Ask your IT team to allow this address if messages are filtered.

### Daily digest

The daily digest combines the day's updates into one message. It is sent at 08:00 in the workspace time zone and is turned off by default. A person who has no new updates does not receive a digest for that day.

## Audit and data

### Audit log

The audit log records changes to settings, roles and security options, with the name of the person who made each change. Audit log entries are kept for 365 days. Open it from Admin > Audit log and filter by person, date or type of change.

The log cannot be edited, not even by an Owner. Viewing a ticket is not recorded, but exporting data is.

### Exporting data

Owners can export tickets as CSV files from Settings > Data > Export. Large exports are prepared in the background, and NimbusDesk sends an email when the file is ready. The export link stays available for 24 hours. After that, start a new export.

An export contains ticket fields and comments. It does not contain attachments. Attachments must be downloaded from the tickets or through the API.

### Deleted items

Deleted tickets and files stay in the trash for 30 days. After that they are removed for good and cannot be recovered. An Owner or Admin can restore an item from Admin > Trash. Items in the trash still count towards the storage limit.

## Integrations

### Calendar sync

Calendar sync copies ticket due dates to an external calendar. Turn it on in Settings > Integrations > Calendar. NimbusDesk checks for changes every 15 minutes. The sync runs in one direction only, so moving an event in the calendar does not change the ticket.

### Webhooks

A webhook sends ticket events to another system. Create one in Settings > Developer > Webhooks and enter an HTTPS address. NimbusDesk tries a failed webhook delivery 5 times and then marks it as failed.

A delivery counts as successful when the receiving system answers with a 2xx status code within 10 seconds. Use the Send test button to check the connection before you rely on it.

### API keys

Create API keys in Settings > Developer > API keys. A key is shown only once, when it is created, so store it in a password manager. Every new key must have an expiry date of no more than 12 months.

Give each integration its own key. When one integration is retired, you can then revoke its key without affecting the others. A key has the same permissions as the role of the person who created it.

## Settings that need extra care

Some settings can lock people out or remove data. Read this table before you change them.

| Setting | Risk | Before you change it |
|---|---|---|
| IP allowlist | You can block your own network | Add your current address first |
| Require SSO | Members cannot use passwords | Test the connection with one account |
| Workspace address | Old links stop working | Tell customers about the new address |
| Delete custom field | Stored values are lost | Export tickets first |
