# Test results

The control program ran all tests of the app on a clean machine.

- All tests: 181 of 181 passed
- Tests that the Builder never saw: 0 of 0 passed

## Acceptance tests

| Test | Result |
| --- | --- |
| search-req1.test.tsx: [REQ-1.a] part of a name lists only that user, while typing | passed |
| search-req1.test.tsx: [REQ-1.b] part of an email matches, whatever the capitals and the spaces at the ends | passed |
| search-req1.test.tsx: [REQ-1.c] accents count: Jose does not find José | passed |
| search-req1.test.tsx: [REQ-1.d] a deactivated user is found and shown as Deactivated | passed |
| search-req1.test.tsx: [REQ-1.e] an emptied box, or one with only spaces, lists everyone again | passed |
| search-req1.test.tsx: [REQ-1.g] a recruiter gets no search box and no user | passed |
| search-req1.test.tsx: [REQ-1.h] without a connection the page says that loading failed | passed |
| search-req2.test.tsx: [REQ-2.a] a search that matches nobody says No users match | passed |
| search-req2.test.tsx: [REQ-2.b] emptying the box takes the message away and lists everyone | passed |
| search-req3.test.tsx: [REQ-3.a] after the Edit page the box is empty and everyone is listed | passed |
| search-req3.test.tsx: [REQ-3.b] after a reload the box is empty and everyone is listed | passed |
| search-req4.test.tsx: [REQ-4.a] during a search, Download CSV asks for the whole list | passed |
| search-req4.test.tsx: [REQ-4.b] with No users match, Download CSV still asks for the whole list | passed |
| search-req4.test.tsx: [REQ-4.c] without a connection during a search, the page says the download failed | passed |

## Failed tests

None
