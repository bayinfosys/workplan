# Workplan 2026-12-08-board-preview: board preview

The board page carries a description and a preview image, and asks
search engines not to index it.

## Goal

A link to the board, for any repository, shared on X, LinkedIn, Slack
or Discord, shows workplan's board card with a title and a
description; search engines leave the board out of their indexes.
REFERENCE.md's card snippet works for any default branch.

## Context

- src/workplan/web/index.html: its head holds charset, viewport,
  `<title>workplan</title>`, an empty icon and app.css; no description,
  no og: or twitter: tags
- workplan-web serves that file, unchanged, at /board/, from workplan
  master at each build; `wp serve` serves it locally
- workplan-web's robots.txt no longer disallows /board/
- workplan-web's 2026-12-08-social-cards makes
  https://workplan.bayis.co.uk/cards/bayinfosys-workplan.png, workplan's
  card as a 1200x630 PNG, at each build
- REFERENCE.md, Card: the `<img>` snippet names
  raw.githubusercontent.com/OWNER/NAME/master/workplans/board.svg
- raw.githubusercontent.com resolves HEAD to the default branch

## Findings

- preview bots read the HTML as served and run no script, and the site
  serves the same file for every query string, so the page's preview
  is one image for every repository
- preview bots read og: tags whatever a robots meta tag says; search
  engines honour `noindex`

## Decisions

1. The page names workplan's card on the site, by absolute URL, as its
   og:image, with its size and alt text, and `summary_large_image`. A
   preview of the board's own repository needs a server that reads the
   query; REFERENCE.md says what such a server does, and the project
   runs none.
2. `<meta name="robots" content="noindex">` in the page: the board shows
   other people's repositories.
3. No og:url: the page's address varies with the query.
4. The snippet names HEAD in place of master.

## Tasks

0000  The board page's description and preview
0001  REFERENCE.md: HEAD in the card snippet, and board previews

## Dropped
