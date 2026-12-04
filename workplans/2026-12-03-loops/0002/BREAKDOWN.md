# Breakdown

- hooks.run: `git status --porcelain --untracked-files=all` before and
  after the hook's command; on a difference, the failure message names
  the changed paths
- tests: a hook that writes a tracked file, an untracked file and an
  ignored file
- README.md's Hooks: the rule, with the reason: a check must reproduce
  the committed files
- PROTOCOL.md section 12, where it says the commands run their hooks
