# Notes on the prototype

## What I chose
- Search box label: "Search by name or email". It sits above the list.
- A refused new password shows today's one message, "Sign-in failed. Check your details, or try again in 15 minutes." It doesn't say what is wrong with the password, and on this step it may read as a lock. Please check this.
- Failure texts, field labels and button names on screens that exist today are my wording. The real app's words stay.
- The top bar shows the person's name, as the code map says (brand.md says email).
- "Downloaded", "Saved" and similar messages show that a button worked. No file is really made.
- Sign-in fields are filled in already. Any six digits work except 000000, and a password under 12 characters is refused.
- The long name (100 characters) and email (254) belong to a made-up admin.
- The delivery manager signs in and sees pages as the recruiter does, so there is no separate set of screens.
- industry.md: the data is invented (P10), nothing new is collected (P1), only admins see the list (P6), and changes are logged (P6).

## Not in the prototype
- REQ-7.d and REQ-9.f: the server refuses these; there is nothing to see.
- REQ-7.g: would show like "Sign in: took over 10 minutes", with no screen of its own.
- REQ-7.c and REQ-8.c: the lock after 5 wrong tries is not counted.
- A first sign-in without an authenticator (its setup and recovery codes) is unchanged and not shown.

## Changes
- First version.
- Fixed the path "Find a user and deactivate her": while the confirmation is open, the list behind it can't be reached, so "Deactivate" means the confirmation's button. It looks the same.
