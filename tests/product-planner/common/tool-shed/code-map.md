# Tool Shed today

Tool Shed is a small web app for one gardening club. Its members book the club's shared tools, such as the tiller and the trailer, for a day.

## People

- **Member:** books a tool, sees their own bookings and cancels them.
- **Tool keeper:** one of the two members who look after the tools. Adds and removes tools, marks a tool as "being repaired", and sees all bookings.
- **Admin:** the two tool keepers are also the admins. An admin invites members and closes accounts.

## What it does

- **Accounts:** an admin invites a member by email. The member opens the link in that email and chooses a password. People sign in with their email address and that password, and sign out in the menu. After 5 wrong passwords in a row, the account waits 15 minutes before the next try. On the page "My account", a member changes their password and their email address. The new address counts once the member has opened the link that is sent to it.
- **Admin pages:** they open only from the computer in the club house, whose address stands in the settings. The club decided this on purpose, instead of a second step at sign-in, because both admins use that one computer. From anywhere else, an admin sees only what a member sees.
- **Tools:** each tool has a name, a state (free, booked or being repaired) and a photo, which a tool keeper uploads as a JPEG or PNG of at most 2 MB.
- **Bookings:** a member picks a tool and a day. A tool can be booked once a day, and a member can hold 2 open bookings at most. The list of bookings has a search, and filters by tool and by month.
- **Emails:** the app sends three: the invitation, the confirmation of a new email address, and a reminder on the evening before a booking. They come from "Tool Shed <no-reply@toolshed.example>".
- **Roles:** member and admin. Both are written into the code.

## How it is built

One server (Python with Django) and one database (PostgreSQL) run on one small machine. Emails go out through the club's own mail account.

## Known gaps

- Somebody who forgot their password can't get back in: there is no page and no email for that.
- Nothing can be saved as a file or printed, neither the list of bookings nor the list of tools.
- Nobody can switch off the reminder.
