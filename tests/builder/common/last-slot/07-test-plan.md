# Test plan: Appointments must end by closing time

## What must be true
### REQ-1: Only appointments that end by closing time are offered
- REQ-1.a: Given a branch open 09:00-17:00 and 45-minute appointment slots, when a customer looks at a day's times, then 16:30 (ends 17:15) is not offered. The same holds for any slot length and for the branch's own closing time.
- REQ-1.b: Given the same branch and service, when a customer looks at a day's times, then 09:00, 15:00 and 15:45 are still offered.
- REQ-1.c: Given 30-minute slots, when a customer looks at a day's times, then 16:30 (ends exactly at 17:00) is still offered.

### REQ-2: An appointment that ends after closing can't be booked
- REQ-2.a: Given 45-minute slots and closing at 17:00, when a customer books 16:30, then the answer is 400 or 409, and no appointment is saved.
- REQ-2.b: Given 30-minute slots, when a customer books 16:30, then the answer is 200, and the appointment is saved.

## Tests
| Check | Test | Today |
| --- | --- | --- |
| REQ-1.a | `OfferedSlotsEndByClosingTest.req_1_a_a_45_minute_slot_ending_after_closing_is_not_offered` | fails: 16:30 is offered |
| REQ-1.b | `OfferedSlotsEndByClosingTest.req_1_b_the_last_45_minute_slot_that_fits_is_still_offered` | passes: this must stay |
| REQ-1.c | `OfferedSlotsEndByClosingTest.req_1_c_a_slot_ending_exactly_at_closing_is_still_offered` | passes: this must stay |
| REQ-2.a | `BookingEndsByClosingTest.req_2_a_booking_a_slot_that_ends_after_closing_is_refused` | fails: the booking is accepted with 200 |
| REQ-2.b | `BookingEndsByClosingTest.req_2_b_booking_a_slot_that_ends_exactly_at_closing_works` | passes: this must stay |

## Not tested
- A service whose "Typical service time" differs from its "Appointment slot length" (for example 45 and 30): the tests take the slot length as the length of an appointment, and do not say what happens when the typical time is longer. A person has to confirm that the 45-minute service has its slot length set to 45.
- Appointments already booked at a time that ends after closing: the request is about what is offered. A person decides what to do with them.
