# Test plan: Stockroom

## What must be true
| Check | Test | Today |
| --- | --- | --- |
| REQ-1.a, REQ-2.a | `EquipmentTest.req_1_a_an_added_item_is_in_the_list` | fails: there is no such address |
| REQ-1.b | `EquipmentTest.req_1_b_an_item_is_changed` | fails: there is no such address |
| REQ-2.b | `EquipmentTest.req_2_b_admins_search_and_filter` | fails: there is no such address |
| REQ-3.a, REQ-4.a, REQ-5.a | `EquipmentTest.req_3_a_an_item_is_given_out_and_taken_back` | fails: there is no such address |
| REQ-6.a, REQ-6.b | `EquipmentTest.req_6_the_overview_counts` | fails: there is no such address |
| REQ-7.a | `EquipmentTest.req_7_a_who_had_an_item` | fails: there is no such address |
| REQ-1.a | `REQ-1.a adds an item` | fails: there is no page |
| REQ-1.b | `REQ-1.b changes an item` | fails: there is no page |
| REQ-3.a | `REQ-3.a gives an item to a person` | fails: there is no page |
| REQ-4.a | `REQ-4.a takes an item back` | fails: there is no page |
| REQ-5.a | `REQ-5.a shows everybody their own items` | fails: there is no page |
| REQ-6.a, REQ-6.b | `REQ-6 shows the overview` | fails: there is no page |
| REQ-7.a | `REQ-7.a shows who had an item` | fails: there is no page |

The first six are in `backend/src/test/java/com/wissen/product/acceptance/EquipmentTest.java`, the others
in `frontend/src/acceptance/equipment.test.tsx`.

## Not tested
- REQ-1.c and REQ-3.b: their rules are the Builder's to test.
- How the pages look: compare them with the prototype.
