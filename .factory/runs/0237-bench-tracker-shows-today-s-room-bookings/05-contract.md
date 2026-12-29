# Agreement: Today's room bookings

## Apps
- Room Booking (`roombooking`): offers `GET /api/apps/bookings/today`; uses nothing from the others.
- Bench Tracker (`benchtracker`): offers nothing new to the others; uses `GET /api/apps/bookings/today` of Room Booking.

## Calls

### GET /api/apps/bookings/today
Offered by: Room Booking
Used by: Bench Tracker

Gives all of today's bookings that aren't cancelled, ended ones too.

**Who may call it**
- Only the server of an app that has its own key in Room Booking. Today that is `benchtracker`. A browser never calls it.
- The key goes in the header `Authorization: Bearer <key>`, exactly once. A session cookie doesn't count.
- The key is random, has 32 or more visible ASCII characters and no spaces. The same value is in the private settings of both apps. Each app reads it at its start. Any other value counts as no key: Room Booking refuses, and Bench Tracker doesn't call.
- **To check before building:** this header is assumed, because the code wasn't there to read. It must be the form that Bench Tracker's own calls under `/api/apps/` use. If it isn't, or if there are no such calls, stop and have this agreement corrected first.

**Request**
- `GET`, no parameters and no body. Only over HTTPS; unencrypted only on one's own computer.
- Bench Tracker follows no redirect, doesn't retry, and waits 5 seconds at most for the whole answer.

**Answer: 200, `application/json`, `Cache-Control: no-store`**

One object with `bookings`: a list, always there, empty when there are none. Each entry has exactly these five fields, all of them text and never null:

| Field | What it holds |
| --- | --- |
| `room` | Name of the room, 1 to 50 characters |
| `start` | Start in India time (`Asia/Kolkata`), 24 hours, `HH:mm`, such as `09:00` |
| `end` | End, in the same form. Always on the same day as the start |
| `title` | Title as typed, 1 to 100 characters. Plain text that may contain HTML signs; whoever shows it must not run it |
| `bookedBy` | Name of the person who booked, 1 to 100 characters |

- Today is the India day by Room Booking's clock when the call arrives.
- Order: by start, then by room name ignoring capitals. Bench Tracker shows this order and doesn't sort again.
- Bookings of a removed room or a switched-off person that weren't cancelled are on the list, without a mark. Two entries for the same room name may overlap.
- There are no pages. No email address, id, role or other data is given.

**Errors**

Error answers hold no booking data. Bench Tracker looks only at the status, never at the text.

| Status | When |
| --- | --- |
| 401 | No key, a wrong key, or no usable key set in Room Booking |
| 404 | A correct key, but another path or method under `/api/apps/` |
| 500 | The list can't be read, or the call can't be recorded |

Bench Tracker treats all of these the same way: any status other than 200, no whole answer within 5 seconds, no connection, or an answer that isn't as described above. The page then says "Today's bookings can't be loaded" and shows no list. Bench Tracker ignores fields that it doesn't know.

**Record**

Room Booking records the time, the app (`benchtracker` or `unknown`) and the result (`answered`, `refused`, `failed`). At most 100 entries for unknown callers are written per India day. Neither app logs the key, names or titles.

**Example**

The key is made up for tests. Never set it in a deployed app.

```json
{
  "request": {
    "method": "GET",
    "path": "/api/apps/bookings/today",
    "headers": {
      "Authorization": "Bearer made-up-key-for-tests-only-000001"
    }
  },
  "answer": {
    "status": 200,
    "body": {
      "bookings": [
        { "room": "Neem", "start": "09:00", "end": "09:30", "title": "Standup", "bookedBy": "Asha" },
        { "room": "Banyan", "start": "10:00", "end": "11:00", "title": "Review", "bookedBy": "Ravi" },
        { "room": "Tulsi", "start": "10:00", "end": "10:30", "title": "Interview panel", "bookedBy": "Farah Sheikh" }
      ]
    }
  }
}
```

## Old callers keep working
- **New Room Booking, old Bench Tracker:** the call is new, so nobody uses it yet. No existing call of Room Booking changes.
- **Old Room Booking, new Bench Tracker** (also after going back): the old version refuses the call or answers with something else. The page says "Today's bookings can't be loaded", and the rest of Bench Tracker works.
- **No key yet, or different keys:** both apps start and work. The page shows the same message until both have the same key and were restarted.
- Bench Tracker's own calls under `/api/apps/` and their keys don't change.

## Order of release
1. **Room Booking.** It adds the call, the record and the line in the Book dialog. Without a key it refuses every call, so nothing is given out. People who book are told before their names show anywhere else.
2. **Bench Tracker.** It adds the page. The call that it needs is already there.

The key can be set in both apps before or after step 2. Setting it takes a restart of each app, which signs its users out. To go back, take Bench Tracker back first, then Room Booking; the other order is safe too, but the page then shows its message.
