# Support article: Calendar sync shows old or missing events

Version: 2.1 | Last updated: 2026-07-02

This article helps you when due dates in NimbusDesk do not match the events in your external calendar. It applies to release 2.1.

## How the sync works

### Timing

Calendar sync checks for changes every 5 minutes. A new due date can therefore take a few minutes to appear. The time does not depend on the plan.

### Direction

NimbusDesk writes to the calendar but does not read from it. If you move or delete an event in the calendar, the ticket keeps its due date, and the event comes back at the next sync.

## Common symptoms

### No events appear at all

1. Open Settings > Integrations > Calendar and check that the status is Connected.
2. If the status is Expired, select Reconnect and sign in to the calendar service again.
3. Check that the calendar NimbusDesk writes to is visible in your calendar program.
4. Open a ticket that has a due date and is assigned to you. Tickets without a due date are never copied.

### Events are one or more hours wrong

The time zone in your NimbusDesk profile differs from the time zone of the calendar. Correct the profile first. Existing events are updated at the next sync, so do not correct them by hand.

### Events appear twice

This happens when two people connect the same shared calendar. Decide who owns the connection and ask the other person to select Disconnect. The duplicate events disappear within one hour.

### Solved tickets are still shown

An event is removed when the ticket is closed, not when it is solved. If you want to remove it sooner, clear the due date in the ticket.

## Limits

### How many events are copied

NimbusDesk copies due dates for the next 90 days. Later dates are added as they come closer. A connection can hold up to 1,000 events. When the limit is reached, the events that are furthest away are left out.

### Which calendars are supported

Any calendar service that supports CalDAV can be connected. A subscription link that can only be read is not enough, because NimbusDesk needs permission to write.

## If the problem continues

Select Send diagnostic report on the Calendar page. The report contains the times of the last 20 syncs and any error codes. It does not contain the titles of your tickets. Include the report number when you contact support.
