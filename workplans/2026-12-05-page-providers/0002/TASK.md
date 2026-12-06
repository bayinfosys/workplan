# The repository in the header

A provider that reads a repository by name shows the name in the
header, with its host underneath.

Effects:

- the interface gains name: the repository's name, or null
- github.js: name is OWNER/NAME; local.js and the refusing provider:
  null
- index.html: a header block after the brand, the name over the host
  in the style of a workplan's title over its branch, hidden when
  name is null

Depends: 0001
Change: feat
Audience: users
