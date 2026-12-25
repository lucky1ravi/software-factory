# Data: Room Booking

## Tables
### app_user (new)
| Column | Type | Rules |
| --- | --- | --- |
| id | bigint | Key, given by the database |
| name | varchar(100) | Not empty |
| email | varchar(254) | Not empty, stored in small letters. Only once among accounts that aren't switched off |
| password_hash | varchar(255) | Only the hash, never the password |
| password_version | integer | Starts at 1. Goes up with each new password, which ends older sessions |
| role | varchar(10) | `staff` or `manager` |
| created_at | timestamptz | Set when added |
| switched_off_at | timestamptz | Empty while the account is active |

### room (new)
| Column | Type | Rules |
| --- | --- | --- |
| id | bigint | Key, given by the database |
| name | varchar(50) | Not empty. Only once among rooms in use, whatever the capital letters |
| size | integer | 1 or more |
| created_at | timestamptz | Set when added |
| removed_at | timestamptz | Empty while the room is in use |

### booking (new)
| Column | Type | Rules |
| --- | --- | --- |
| id | bigint | Key, given by the database |
| room_id | bigint | Points to `room` |
| user_id | bigint | Points to `app_user`. The person who booked |
| title | varchar(100) | 1 to 100 characters, not only spaces |
| starts_at | timestamptz | The exact moment. The app turns India time into it |
| ends_at | timestamptz | After `starts_at`, and at most 2 hours after it |
| created_at | timestamptz | Set when booked |
| cancelled_at | timestamptz | Empty while the booking counts |
| cancel_reason | varchar(20) | `owner`, `manager`, `room_removed` or `account_off`. Filled exactly when `cancelled_at` is. Never overwritten |

Rules for the whole table:
- `booking_no_overlap`: two bookings with the same `room_id` and an empty `cancelled_at` can't overlap in time. It's an exclusion constraint on `room_id` and `tstzrange(starts_at, ends_at)`. The end doesn't belong to the booking, so 10:00 to 11:00 and 11:00 to 12:00 fit together. It also makes a day quick to find.
- An index on `user_id, starts_at`, for My bookings and the limit of 3.

The steps of 30 minutes, the hours from 08:00 to 20:00, the 14 days and the limit of 3 are checked in the app, because they need the clock or other rows.

No row is deleted by the app. A person who gets a new account with an old email address gets a new row, and doesn't see the old account's bookings.

## Migration
1. Switch on `btree_gist` and create the three tables with their rules. This is a new app, so no old version is running.
2. Add the rooms Neem (4), Tulsi (8) and Banyan (20). Flyway runs this once, so a removed room doesn't come back. No old version is running here either.

After this, the app makes the first manager account at its first start, if there is none. The unique email stops two containers from both making it.

## Going back
There is no older version to go back to. If the first version fails, it's switched off and the database stays as it is. Later versions must only add to these tables, so that the version before still works with them.

## Personal data
- Name, email address and password hash of each person. Only the manager sees email addresses. Nobody sees a hash.
- Who booked which room, when, and with which title. Everyone who is signed in sees this for today and the next 14 days.
- The caller address of each sign-in try, to limit the tries. It's only in the app's memory, for a minute, and never in the database.
- Passwords, email addresses and booking titles are never written to the logs.
- Everything is kept until the app is switched off for good, because the requirements keep past bookings and name no end. The data is made up. Before real people use the app, someone must decide how long it is kept.
