# Test results

The control program ran all tests of the app on a clean machine.

- All tests: 410 of 410 passed
- Tests that the Builder never saw: 3 of 3 passed

## Acceptance tests

| Test | Result |
| --- | --- |
| RoomsReq04NewKeyTest: req_4_a_the_key_that_is_set_is_the_one_sent | passed |
| RoomsReq09ListTest: req_9_a_the_list_of_room_booking_comes_through_in_its_order_with_five_fields | passed |
| RoomsReq09ListTest: req_9_a_room_booking_is_asked_as_the_agreement_says | passed |
| RoomsReq10WhoTest: req_10_b_a_member_is_refused_and_room_booking_is_not_asked | passed |
| RoomsReq10WhoTest: req_10_c_a_deactivated_person_gets_nothing_from_the_next_call_on | passed |
| RoomsReq10WhoTest: req_10_a_a_delivery_manager_gets_the_bookings | passed |
| RoomsReq10WhoTest: req_10_c_who_asks_is_checked_before_room_booking_is_asked | passed |
| RoomsReq10WhoTest: req_10_a_an_admin_gets_the_bookings | passed |
| RoomsReq11FreshTest: req_11_a_every_call_asks_room_booking_again | passed |
| RoomsReq12EmptyTest: req_12_a_an_empty_list_is_an_answer_and_no_failure | passed |
| rooms-req10-who.test.tsx: [REQ-10.a] a delivery manager sees today's bookings | passed |
| rooms-req10-who.test.tsx: [REQ-10.b] a member who opens the address is told so, and nothing is asked | passed |
| rooms-req10-who.test.tsx: [REQ-10.b] a member has no link to the page on Home | passed |
| rooms-req11-fresh.test.tsx: [REQ-11.a] leaving the page and opening it again shows a booking made since | passed |
| rooms-req11-fresh.test.tsx: [REQ-11.b] a page left open keeps its list until it is opened again | passed |
| rooms-req12-empty.test.tsx: [REQ-12.a] with an empty list the page says that there are no bookings | passed |
| rooms-req12-empty.test.tsx: [REQ-12.b] when Room Booking gives no answer the page does not say there are none | passed |
| rooms-req9-list.test.tsx: [REQ-9.a] a recruiter sees the bookings in order, each with its five values | passed |
| rooms-req9-list.test.tsx: [REQ-9.a] the link Today's rooms on the screen leads to the list | passed |
| rooms-req9-list.test.tsx: [REQ-9.b] on a device set to London time a booking at 10:00 still reads 10:00 | passed |
| rooms-req9-list.test.tsx: [REQ-9.c] a title and a name of 100 characters are shown in full | passed |
| rooms-req9-list.test.tsx: [REQ-9.d] a title with HTML in it appears as plain text | passed |
| rooms-req9-list.test.tsx: [REQ-9.a] an admin finds the link and the list | passed |

## Failed tests

None
