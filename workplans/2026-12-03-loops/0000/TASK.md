# patch add and patch gen give the next steps

`patch add` and `patch gen` return `next` and say the tree is
unchanged.

Effects:

- `wp patch add NNNN FILE` and `wp patch gen NNNN` print "the tree is
  unchanged", then `next:` with `wp patch show NNNN`, `wp patch apply
  NNNN` and `wp patch accept NNNN`
- `--json` carries the same `next` list
- `--prompt` output is unchanged

Depends: none
Change: feat
Audience: users
