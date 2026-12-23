# How smart-queue looks

Taken from its code on 23 December 2026: `backend/src/main/resources/static`. It uses Bootstrap 5 with its own colours.

## Colours

| Use | Colour |
| --- | --- |
| Main colour, buttons, links | indigo `#4F46E5`, on hover `#3730A3` |
| Second colour | sky blue `#0EA5E9` |
| Page background | `#F4F6FB` |
| Text, quiet text | `#1E293B`, `#64748B` |
| Called or being served | green `#16A34A` |
| On hold or skipped | amber `#F59E0B` |
| Cancelled | grey `#94A3B8` |

## Type and shape

- Font: `system-ui`. Text is 16 px.
- Cards are white, without a border, with 14 px corners and a very light shadow. A card's title stands above a thin line.
- Buttons have 6 px corners. On the staff screen they are very large, with 14 px corners.
- Icons: simple line icons, in front of menu items and headings.

## Pages

- **Header:** a bar that goes from dark indigo to indigo, with the logo on the left: people in a small white square, and "Smart Queue". Then the menu, a bell and "Logout".
- **Login:** the whole page goes from dark indigo over indigo to sky blue. On the left are a large headline and four advantages, and on the right a white box with the tabs "Login", "I'm a customer" and "Register organization".
- **Customer:** the token is a white ticket with a thick coloured edge on the left. The number, such as `A-57`, is very large. Small boxes show the place in the queue and the waiting time.
- **Staff:** a dark indigo panel shows the current token very large, with large buttons under it.
- **Admin:** a white menu on the left, coloured boxes with the most important numbers, then charts and tables.
- **Display board:** almost black, with very large token numbers.

## Words

Short and friendly: "Get token", "Your turn", "No notifications yet".
