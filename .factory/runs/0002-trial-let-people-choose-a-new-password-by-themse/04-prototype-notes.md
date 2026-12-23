# Notes on the prototype

## What I chose
- The entry point is a "Forgot password?" link under the Login button. People log in with their email address.
- The registration password rules aren't in the files. "At least 6 characters" is a placeholder; the real rules apply.
- Expired, used, replaced and deactivated-account links all show the same page, which asks for a new link.
- A 6th request, a failed email, an unknown address and a deactivated account show the same page as a normal request.
- The dashed boxes and the mailbox are aids for the walkthrough and aren't part of the app. The boxes say what happened behind the page.
- The login and reset screens are shared by all three roles. They're listed under Customer, and "Viewing as" follows whoever is using them.
- The wording of the headline, the four advantages, the menus and the email is made up.
- After the change, the person goes to the login page with a confirmation.

## Not in the prototype
- REQ-10: the email to the account owner is sent in the background.
- REQ-14: the email to the organization admin is sent in the background.
- The record of sending failures has no screen for whoever runs the app. One sample entry is shown in the dashed box on "Link requested: sending failed".

## Changes
- First version. The two comments ("Please write the brief") ask for no change to the prototype.
- Screens opened after a password change now use a new sample password, and the old one is refused.
- A completed visit leaves the queue. "Waiting again" shows only after a password change, and "Call next" calls the next number (made-up names).
- "Logout" on "My counter: password changed elsewhere" puts A-57 back at place 1.
