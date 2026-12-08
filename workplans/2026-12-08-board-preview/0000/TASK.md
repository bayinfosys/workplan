# The board page's description and preview

The board page's head carries a description, og: and twitter: tags
naming workplan's card on the site, and noindex.

Effects:

- src/workplan/web/index.html: description; robots noindex; og:type,
  og:site_name, og:title, og:description, og:image as
  https://workplan.bayis.co.uk/cards/bayinfosys-workplan.png with its
  width, height and alt; twitter:card summary_large_image
- tests/test_serve.py: the page served at / carries noindex, and an
  og:image that is an absolute https URL

Depends: none
Change: feat
Audience: users
