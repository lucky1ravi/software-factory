# Test plan: Today's rooms in Bench Tracker

## What must be true
See 02-prd.md.

## Tests
| Check | Test | Today |
| --- | --- | --- |
| REQ-4.a | `RoomsReq04NewKeyTest.req_4_a_the_key_that_is_set_is_the_one_sent` | fails: there is no call for the bookings (404) |
| REQ-4.b | `RoomsReq04KeyTest.req_4_b_with_no_usable_key_the_app_starts_people_sign_in_and_no_call_is_made` | fails: the app doesn't start with the key "not-set" |
| REQ-4.c | `RoomsReq04OtherKeyTest.req_4_c_when_room_booking_has_another_key_the_list_cannot_be_loaded` | fails: there is no call (404) |
| REQ-5.a | `RoomsReq05SecretTest.req_5_a_nothing_sent_to_the_browser_holds_the_key` | fails: there is no call (404) |
| REQ-5.b | `RoomsReq05SecretTest.req_5_b_no_log_holds_the_key_after_an_accepted_a_refused_and_a_failed_call` | fails: there is no call (404) |
| REQ-5.d | `RoomsReq05PlainAddressTest.req_5_d_no_key_is_sent_to_an_unencrypted_address` | fails: there is no call (404) |
| REQ-9.a | `RoomsReq09ListTest.req_9_a_the_list_of_room_booking_comes_through_in_its_order_with_five_fields` | fails: there is no call (404) |
| REQ-9.a | `RoomsReq09ListTest.req_9_a_room_booking_is_asked_as_the_agreement_says` | fails: there is no call (404) |
| REQ-10.a | `RoomsReq10WhoTest.req_10_a_a_delivery_manager_gets_the_bookings` | fails: there is no call (404) |
| REQ-10.a | `RoomsReq10WhoTest.req_10_a_an_admin_gets_the_bookings` | fails: there is no call (404) |
| REQ-10.b | `RoomsReq10WhoTest.req_10_b_a_member_is_refused_and_room_booking_is_not_asked` | fails: 404 instead of 403 |
| REQ-10.c | `RoomsReq10WhoTest.req_10_c_a_deactivated_person_gets_nothing_from_the_next_call_on` | fails: there is no list before the deactivation either |
| REQ-10.c | `RoomsReq10WhoTest.req_10_c_who_asks_is_checked_before_room_booking_is_asked` | fails: a member gets 404 instead of 403 |
| REQ-11.a | `RoomsReq11FreshTest.req_11_a_every_call_asks_room_booking_again` | fails: there is no call (404) |
| REQ-12.a | `RoomsReq12EmptyTest.req_12_a_an_empty_list_is_an_answer_and_no_failure` | fails: there is no call (404) |
| REQ-13.a | `RoomsReq13UnavailableTest.req_13_a_no_answer_within_5_seconds_is_given_up` | fails: there is no call (404) |
| REQ-13.a | `RoomsReq13UnavailableTest.req_13_a_positions_still_answer_while_room_booking_refuses` | passes: this must stay |
| REQ-13.b | `RoomsReq13UnavailableTest.req_13_b_a_refused_call_gives_no_earlier_list` | fails: there is no list to begin with |
| REQ-13.c | `RoomsReq13UnavailableTest.req_13_c_an_error_of_room_booking_gives_the_one_failure` | fails: 404 instead of 502 with its code |
| REQ-13.c | `RoomsReq13UnavailableTest.req_13_c_an_unreadable_answer_gives_no_partial_list` | fails: 404 instead of 502 with its code |
| REQ-13.c | `RoomsReq13NotSetUpTest.req_13_c_with_no_address_and_key_the_list_cannot_be_loaded` | fails: 404 instead of 502 with its code |
| REQ-9.a | `[REQ-9.a] a recruiter sees the bookings in order, each with its five values` | fails: there is no page |
| REQ-9.a | `[REQ-9.a] the link Today's rooms on the screen leads to the list` | fails: there is no link |
| REQ-9.a | `[REQ-9.a] an admin finds the link and the list` | fails: there is no link |
| REQ-9.b | `[REQ-9.b] on a device set to London time a booking at 10:00 still reads 10:00` | fails: there is no page |
| REQ-9.c | `[REQ-9.c] a title and a name of 100 characters are shown in full` | fails: there is no page |
| REQ-9.d | `[REQ-9.d] a title with HTML in it appears as plain text` | fails: there is no page |
| REQ-10.a | `[REQ-10.a] a delivery manager sees today's bookings` | fails: there is no page |
| REQ-10.b | `[REQ-10.b] a member who opens the address is told so, and nothing is asked` | fails: the address leads to Home |
| REQ-10.b | `[REQ-10.b] a member has no link to the page on Home` | passes: this must stay |
| REQ-11.a | `[REQ-11.a] leaving the page and opening it again shows a booking made since` | fails: there is no page |
| REQ-11.b | `[REQ-11.b] a page left open keeps its list until it is opened again` | fails: there is no page |
| REQ-12.a | `[REQ-12.a] with an empty list the page says that there are no bookings` | fails: there is no page |
| REQ-12.b | `[REQ-12.b] when Room Booking gives no answer the page does not say there are none` | fails: the list is never asked for |
| REQ-13.a | `[REQ-13.a] after the server gave up waiting the message shows, and Positions opens` | fails: there is no page |
| REQ-13.b | `[REQ-13.b] a refused list shows only the message, with no earlier booking` | fails: there is no page |
| REQ-13.c | `[REQ-13.c] without a connection the same message shows` | fails: there is no page |
| REQ-13.c | `[REQ-13.c] an answer of the server that can't be read gives the same message` | fails: there is no page |
| REQ-13.c | `[REQ-13.c] a failed answer is not tried again by itself` | fails: there is no page |

## Contract
| Call | Test |
| --- | --- |
| GET /api/apps/bookings/today | `RoomsReq09ListTest.req_9_a_room_booking_is_asked_as_the_agreement_says` |

## Not tested
- REQ-1.a: met by Room Booking, which tests it. The key that Bench Tracker sends is checked under REQ-9.a.
- REQ-1.b: met by Room Booking, which tests it.
- REQ-1.c: met by Room Booking, which tests it.
- REQ-2.a: met by Room Booking, which tests it.
- REQ-2.b: met by Room Booking, which tests it.
- REQ-2.c: met by Room Booking, which tests it.
- REQ-2.d: met by Room Booking, which tests it.
- REQ-2.e: met by Room Booking, which tests it.
- REQ-3.a: met by Room Booking, which tests it.
- REQ-3.b: met by Room Booking, which tests it.
- REQ-6.a: met by Room Booking, which tests it.
- REQ-6.b: met by Room Booking, which tests it.
- REQ-6.c: met by Room Booking, which tests it.
- REQ-6.d: met by Room Booking, which tests it.
- REQ-6.e: met by Room Booking, which tests it.
- REQ-6.f: met by Room Booking, which tests it.
- REQ-7.a: met by Room Booking, which tests it.
- REQ-7.b: met by Room Booking, which tests it.
- REQ-8.a: met by Room Booking, which tests it.
- REQ-8.b: met by Room Booking, which tests it.
- REQ-4.a, the restart and the refusal of the old key, and REQ-4.b in Room Booking: met by Room Booking. The Bench Tracker side is tested above.
- REQ-5.b, Room Booking's logs and call record: met by Room Booking.
- REQ-5.c: that the deployed address uses HTTPS is set in `infra/`. Whoever releases checks it.
- REQ-5, no key in code or database: the Code Reviewer checks it.
- REQ-9.c, no sideways scroll at 360 px: the tests only see that the values are there in full. A person checks the layout.
- REQ-10.c, a session that ended after 30 minutes without use: today's session rule, which would need waiting.
- REQ-13, a Room Booking key set without an address: today the app then doesn't start, and `AppCallsTest` expects that for partner apps.
- Setting names: the tests set `product.apps.partners.roombooking.url` and `.key`, the pattern the code already has, as `05-architecture.md` says to follow it. The values in `infra/` are checked by whoever releases.
