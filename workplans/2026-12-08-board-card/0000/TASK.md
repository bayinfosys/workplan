# The card renderer

card.py renders a repository's board as a 1200x630 SVG from plain
values: its label, the backlog titles, the titles in progress, the
merged titles and the date.

Effects:

- src/workplan/card.py: render(label, backlog, active, merged, day)
  returns the SVG text: NAME large, OWNER/NAME below it, three columns
  with a count and up to five cards each, "+ N more" past five, the
  date at the foot; titles escaped and clipped; the page's colours and
  font stacks; a <title> naming the label and the three counts
- tests/test_card.py: the SVG parses as XML; counts and titles appear;
  a sixth item gives "+ 1 more"; markup in a title is escaped; a long
  title is clipped; an empty board renders

Depends: none
Change: feat
Audience: users
