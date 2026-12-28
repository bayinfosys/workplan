# Draw each reply as it arrives, and keep what was read

The page draws the list of workplans, the selected workplan and the
backlog as each is read; a failed read leaves the last data in place.

Effects:

- src/workplan/web/app.js: on the first load, and when another workplan
  is selected, refresh() draws before the backlog is read; a refresh of
  the workplan shown draws once
- a reply for a workplan that is no longer selected is not drawn
- a failed backlog read keeps the items last read; before any is read
  the page says Loading, or Not loaded after a failure, and gives no
  count
- the error of a failed read leaves the status line when a later refresh
  succeeds
- src/workplan/web/review.js: the rail shows no backlog count before the
  backlog is read

Depends: none
Change: fix
Audience: users
