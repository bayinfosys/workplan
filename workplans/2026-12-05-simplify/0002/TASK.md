# Routing by the rules alone

The route classifier goes.

Effects:

- route.decide: the rules' action and its targets; no source, rule or
  model
- cmd_route prints no choice line on stderr
- config.py, workplans/config.toml and the project template drop
  route.classifier, route.model and route.timeout, with their
  variables
- templates/prompts/route.md removed
- README Configuration, Routing, Templates and Development follow
- test_llm.py loses the classifier tests

Depends: none
Change: refactor
Audience: users
Breaking: route.classifier, route.model and route.timeout are removed; routing uses the rules
