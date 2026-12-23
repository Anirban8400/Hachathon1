# Troubleshooting Guide

Version: 2.0 | Last updated: 2026-03-15

Find the symptom that matches your problem and follow the steps in order. If a page shows a code that starts with ND, look it up in the Error Code Reference as well.

## Sign-in problems

### I keep getting signed out

Sessions end after 60 minutes of inactivity by default. If you are signed out sooner, check that your browser accepts cookies from NimbusDesk and that no extension clears them. A change of network, for example from office to home, does not end a session.

### My account is locked

Wait for the lock to end or ask an administrator to unlock the account. Before you try again, check that Caps Lock is off and that a password manager is not filling in an old password. A phone with an old saved password can lock the account again within minutes.

### The SSO page shows an error

1. Ask an administrator to run **Test connection** in Settings > Security > Single sign-on.
2. Check that the SAML certificate has not expired.
3. Check that your work email address is the same in both systems.
4. Compare the clock of the identity provider with the correct time. A difference of more than 5 minutes causes the sign-in to fail.

### I can sign in but see an empty workspace

You are probably in the wrong workspace. Select the workspace name in the top left corner and choose another one. If only one workspace is listed, ask an administrator whether your groups were changed.

## Email problems

### Notification emails do not arrive

1. Look in the spam or junk folder.
2. Ask your IT team to allow messages from `notify@nimbusdesk.example`.
3. Check that notifications are turned on in Profile > Notifications.
4. Ask a colleague whether they receive messages. If nobody does, the problem is in the company's mail system.

### Customer emails do not become tickets

Check that the forwarding rule in your mail system still points to the workspace's support address. Messages larger than 25 MB are refused by the mail gateway, and the sender receives an error. Messages from blocked senders are listed in Admin > Blocked mail.

## Performance problems

### Pages load slowly

Clear the browser cache and reload the page. If the problem continues, turn off browser extensions one at a time to find the cause. Views that show more than 500 tickets are slower, so add a filter.

### An upload stops before it finishes

Check that the file is smaller than the maximum upload size for your release. If the size is fine, try a wired connection or another browser. Some company networks scan large files and close the connection after a few minutes.

### Search does not find a new ticket

New tickets appear in search after about 2 minutes. If an older ticket is missing, check whether it is in the trash or belongs to a group that you cannot see.

## Integration problems

### A webhook is marked as failed

Open Settings > Developer > Webhooks and select the failed delivery to see the response. Correct the problem in the receiving system and select **Send again**. The most common causes are an expired certificate and a receiving system that answers too slowly.

### The API returns an error

Find the code in the Error Code Reference. Each code has a cause and a recommended action. If a script worked before and now fails with ND-401, check whether its API key has expired.

### An export file is empty

The export uses the filters of the current view. Remove the filters and start again. If the export email has arrived but the link does not open, the link has expired.

## Before you contact support

Collect the following details first. They often save a full day of questions.

- The workspace address and the time of the problem, including the time zone.
- The ND code and the request ID, if the page shows them.
- The browser and its release number.
- The steps that lead to the problem, and whether a colleague sees it too.
