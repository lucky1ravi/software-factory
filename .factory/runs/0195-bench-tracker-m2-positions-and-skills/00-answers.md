## 2026-12-27T07:30:12+00:00, lucky1ravi

1. Is location typed freely or picked from a list? With free typing, the filter offers the locations already used, ignoring capitals and surrounding spaces. (suggested: Typed freely)
   - Choose one: Typed freely | Picked from a list the admin keeps | Picked from a fixed list
2. Which status changes are allowed? Reopening keeps the original date opened. (suggested: Any status to any other)
   - Choose one: Any status to any other | Any change, but cancelled can only go back to open
3. How do the filters and list work? (suggested: One status, one skill and one location at a time, combined; all statuses shown at first; newest date opened first.)
4. What does the CSV hold? Columns would be code name, title, skills, location, status and date opened. (suggested: The positions matching the current filters)
   - Choose one: The positions matching the current filters | Always all positions
5. May two positions have the same code name, even with the same title? One project can have several seats. (suggested: Yes)
   - Choose one: Yes | Same code name yes, but not with the same title | No, each code name is used once
6. Where are skills kept up? Delivery managers can't edit positions, so they need a place to add skills. (suggested: A Skills screen lists all skills, where all three roles add and the admin renames; recruiters and admins can also add one while filling in a position.)
7. Two people edit the same position at once. What happens? (suggested: The second save is refused and the person loads the new values)
   - Choose one: The second save is refused and the person loads the new values | The last save wins
8. What limits apply? (suggested: Code name 60 characters, title 100, location 100, skill name 50, 1 to 10 skills per position, 50 positions per page.)
9. How does date opened work? (suggested: "Today" is the date in India; any past date is allowed; it can be corrected when editing.)

Answer: Use your suggested answers.

## 2026-12-27T11:15:34+00:00, lucky1ravi

1. SkillTest.a_member_and_unnamed_calls_are_refused (line 73, written in an earlier task) expects 403 for GET /api/positions, but this task and its acceptance tests need that call to work. May I change only that line to get("/api/positions/other/more"), an address that stays unnamed, so the test still checks that unnamed calls are refused? (suggested: Yes, change that one line)
   - Choose one: Yes, change that one line | No, leave the test as it is

Answer: Use your suggested answers.

