// workplan serve: the Review view. The page reads left to right: the
// project's workplans, a workplan, its tasks, a task's diff. Loaded before
// app.js: it declares functions only, which call app.js's helpers (view,
// $, operation, markdown, button) and are wired up there.

function renderReview() {
  renderRail();
  renderPlanColumn();
  renderTaskCards();
  renderDiffColumn();
}

// ---------------------------------------------------------------------------
// the rail: the backlog, the workplans not merged, the merged ones

function renderRail() {
  const open = view.railOpen;
  $("rail").classList.toggle("folded", !open);
  $("rail-toggle").textContent = open ? "Hide" : "Show";
  $("rail-toggle").setAttribute("aria-expanded", String(open));
  const body = $("rail-body");
  body.hidden = !open;
  if (!open) return;
  body.innerHTML = "";
  const backlog = button("Backlog", true, () => show("backlog"));
  backlog.className = "quiet rail-backlog";
  backlog.append(Object.assign(document.createElement("span"),
    {className: "count", textContent: view.items.length + " items"}));
  body.append(backlog);
  const current = view.workplans.filter((w) => !w.merged);
  const merged = view.workplans.filter((w) => w.merged).reverse();
  body.append(railList("Current", current), railList("Merged, newest first", merged));
}

function railList(label, rows) {
  const group = document.createElement("div");
  group.className = "rail-group";
  const head = document.createElement("h2");
  head.textContent = label;
  group.append(head);
  if (!rows.length) {
    group.append(Object.assign(document.createElement("p"), {className: "hint", textContent: "None"}));
  }
  for (const w of rows) {
    const b = button(w.id, true, () => selectWorkplan(w.id));
    b.className = "quiet rail-item";
    if (w.id === view.selected) b.setAttribute("aria-current", "true");
    b.disabled = view.busy;
    group.append(b);
  }
  return group;
}

function selectWorkplan(id) {
  if (view.planEditing) return;
  view.selected = id;
  view.planText = null;
  refresh();
}

// ---------------------------------------------------------------------------
// WORKPLAN.md, rendered and edited in place

function renderPlanColumn() {
  const s = view.status;
  $("plan-col").hidden = !s;
  if (!s) return;
  $("review-title").textContent = s.title || s.workplan;
  $("review-branch").textContent = s.branch;
  $("review-remote").textContent = remoteLine(s);
  const notice = $("review-read-only");
  notice.hidden = s.editable;
  notice.textContent = planState(s).merged ? "Merged into master. Read-only."
    : "Read-only. Check out " + s.branch + " to change this workplan.";
  $("plan-edit").hidden = !s.editable || view.planEditing;
  $("plan-edit").disabled = view.busy || view.planText === null;
  if (!view.planEditing) {
    $("plan-doc").innerHTML = view.planText === null ? '<p class="placeholder">Loading</p>'
      : markdown(view.planText.replace(/^# .*\n+/, ""));   // the head shows the title
  }
  renderPlanActions(s);
}

function remoteLine(s) {
  if (!s.remote) return "";
  if (s.ahead === null) return "not on " + s.remote;
  if (!s.ahead && !s.behind) return "up to date with " + s.remote;
  return s.remote + ": " + s.ahead + " ahead, " + s.behind + " behind";
}

function renderPlanActions(s) {
  const actions = $("plan-actions");
  actions.innerHTML = "";
  if (view.planEditing) {
    actions.append(button("Save", false, savePlan), button("Cancel", true, () => {
      view.planEditing = false;
      $("plan-editor").hidden = true;
      $("plan-doc").hidden = false;
      render();
    }));
    return;
  }
  if (!s.editable) return;
  const id = s.workplan;
  const finished = planState(s).finished;
  const merge = button("Merge", false, startMerge);
  merge.disabled = view.busy || !finished;
  merge.title = finished ? "" : "Every task must be complete or dropped first.";
  for (const b of [
    button("Copy prompt", true, () => copyPrompt(() => api.genTask(id, {prompt: true}))),
    button("Paste reply", true, () => askReply("tasks", id)),
    button("Gen tasks", false, () => operation("Generating tasks", () => api.genTask(id),
      (d) => "Generated " + d.tasks.length + " task(s); committed " + d.commit + ".")),
  ]) {
    b.disabled = view.busy;
    actions.append(b);
  }
  actions.append(merge);
}

function editPlan() {
  view.planEditing = true;
  const editor = $("plan-editor");
  editor.value = view.planText;
  editor.hidden = false;
  $("plan-doc").hidden = true;
  render();
  editor.focus();
}

async function savePlan() {
  try {
    await api.editWorkplan(view.status.workplan, $("plan-editor").value);
    say("Saved WORKPLAN.md.");
    view.planEditing = false;
    $("plan-editor").hidden = true;
    $("plan-doc").hidden = false;
    view.planText = null;
    await refresh();
  } catch (e) {
    say(e.message, "error");
  }
}

// ---------------------------------------------------------------------------
// the task cards: one per task, in WORKPLAN.md's order

const STEPPED = ["refinement", "stale", "development", "testing"];

function renderTaskCards() {
  const s = view.status;
  const cards = $("task-cards");
  $("tasks-col").hidden = !s;
  if (!s) return;
  if (!s.tasks.some((t) => t.id === view.selectedTask)) {
    const first = s.tasks.find((t) => STEPPED.includes(t.state)) || s.tasks[0];
    view.selectedTask = first ? first.id : null;
  }
  cards.innerHTML = "";
  if (!s.tasks.length) {
    cards.innerHTML = '<p class="notice">No tasks yet. ' + (s.editable
      ? "Gen tasks, or Copy prompt and Paste reply, under WORKPLAN.md." : "None are defined.")
      + "</p>";
    return;
  }
  for (const t of s.tasks) cards.append(taskCard(t, s.editable));
  if (view.shownTask !== view.selectedTask) {     // bring a new selection into view, once
    view.shownTask = view.selectedTask;
    const selected = cards.querySelector(".task-card.selected");
    if (selected) selected.scrollIntoView({block: "nearest"});
  }
}

function taskCard(t, editable) {
  const card = document.createElement("article");
  const number = t.id.split("/")[1];
  card.className = "task-card" + (t.id === view.selectedTask ? " selected" : "")
    + (t.state === "dropped" ? " dropped" : "");
  const head = document.createElement("div");
  head.className = "task-head";
  const pick = button(number, true, () => {
    view.selectedTask = t.id;
    render();
  });
  pick.className = "quiet task-number";
  pick.setAttribute("aria-pressed", String(t.id === view.selectedTask));
  pick.setAttribute("aria-label", "Select task " + number);
  head.append(pick, Object.assign(document.createElement("span"),
    {className: "state " + t.state, textContent: t.state}));
  card.append(head);
  card.insertAdjacentHTML("beforeend", "<h2>" + esc(t.title || "(no TASK.md)") + "</h2>"
    + (t.effects.length ? "<ul>" + t.effects.map((e) => "<li>" + inline(e) + "</li>").join("")
      + "</ul>" : "")
    + (Object.keys(t.trailers).length ? '<p class="trailers">' + Object.entries(t.trailers)
      .map(([k, v]) => "<span>" + esc(k) + ": " + esc(v) + "</span>").join("") + "</p>" : ""));
  if (t.state === "testing") {
    card.insertAdjacentHTML("beforeend",
      '<p class="staged">Staged: the patch is applied in the tree and the index.</p>');
  }
  if (["complete", "merged"].includes(t.state)) {
    card.insertAdjacentHTML("beforeend", '<p class="commit"><code>' + esc(t.detail) + "</code></p>");
  }
  if (editable) card.append(cardSteps(t, number));
  return card;
}

function cardSteps(t, number) {
  const steps = document.createElement("div");
  steps.className = "actions";
  const offer = (label, states, call, done, quiet) => {
    if (!states.includes(t.state)) return;
    const b = button(label, quiet, () => taskStep(t.id, label + " " + number, () => call(t.id), done));
    b.disabled = view.busy;
    steps.append(b);
  };
  offer("Apply", ["development"], api.applyPatch, () => "Applied " + number + ".");
  offer("Accept", ["development", "testing"], api.acceptPatch, (d) => "Accepted: " + d.commit);
  offer("Reject", ["testing"], api.rejectPatch, () => "Rejected " + number + ".", true);
  if (["unspecified", "refinement", "waiting", "stale", "development"].includes(t.state)) {
    const drop = button("Drop task", true, async () => {
      if (await ask("Drop task " + number + "?",
        "Moves the task to Dropped in WORKPLAN.md and commits WORKPLAN.md. Its files stay.",
        "Drop task")) {
        taskStep(t.id, "Drop task " + number, () => api.dropTask(t.id), (d) => "Dropped: " + d.commit);
      }
    });
    drop.disabled = view.busy;
    steps.append(drop);
  }
  return steps;
}

// A step on a task. A failure's text, such as a hook's output, is kept for
// the task until its next step; nothing stores it.
async function taskStep(id, label, call, done) {
  view.failure = null;
  return operation(label, async () => {
    try {
      return await call();
    } catch (e) {
      view.failure = {task: id, text: e.message};
      throw e;
    }
  }, done);
}

// ---------------------------------------------------------------------------
// the diff column: the selected task's work, by its state

function renderDiffColumn() {
  const s = view.status;
  $("diff-col").hidden = !s;
  if (!s) return;
  const open = view.diffOpen;
  $("diff-col").classList.toggle("folded", !open);
  $("diff-toggle").textContent = open ? "Hide" : "Show";
  $("diff-toggle").setAttribute("aria-expanded", String(open));
  $("diff-body").hidden = !open;
  const merged = planState(s).merged;
  const t = merged ? null : task(view.selectedTask);
  $("diff-title").textContent = merged ? "The squash commit"
    : t ? t.id.split("/")[1] + " " + t.state : "No task";
  if (!open) return;
  const key = merged ? "plan " + s.workplan
    : t ? [t.id, t.state, t.detail].join(" ") : "none";
  const failure = view.failure && t && view.failure.task === t.id ? view.failure.text : "";
  const drawn = [key, view.busy, failure, s.editable, view.diff.key === key && !!view.diff.data,
    view.diff.error].join("|");
  if (drawn === view.diffDrawn) return;
  view.diffDrawn = drawn;

  const body = $("diff-body");
  body.innerHTML = failure ? '<div class="failure" role="alert"><strong>The last step failed'
    + "</strong><pre>" + esc(failure) + "</pre></div>" : "";
  if (merged) return showLoaded(body, key, () => api.showWorkplanDiff(s.workplan),
    (d) => diff(d.diff || ""));
  if (!t) return;
  const number = t.id.split("/")[1];
  if (t.state === "unspecified") return note(body, "No TASK.md yet.");
  if (t.state === "dropped") return note(body, "Dropped.");
  if (t.state === "waiting") {
    const open = t.depends.filter((d) => !["complete", "merged"].includes((task(d) || {}).state));
    return note(body, "Waits for " + open.map((d) => d.split("/")[1]).join(", ") + ".");
  }
  if (["refinement", "stale"].includes(t.state)) {
    if (t.state === "stale") note(body, "The patch no longer applies. Produce it again.");
    return s.editable ? body.append(produceSteps(t, number)) : note(body, "No patch yet.");
  }
  showLoaded(body, key, () => api.showPatch(t.id), (d) =>
    '<p class="commit-line"><code>' + esc(d.commit_msg || "(no commit message)") + "</code></p>"
    + '<pre class="stat">' + esc(d.stat) + "</pre>" + diff(d.text || ""));
  if (s.editable && ["development", "testing"].includes(t.state)) body.append(patchSteps(t, number));
}

function note(body, text) {
  body.insertAdjacentHTML("beforeend", '<p class="notice">' + esc(text) + "</p>");
}

// Draw what a fetch returned for key, fetching it once when needed.
function showLoaded(body, key, fetch, draw) {
  const box = document.createElement("div");
  body.append(box);
  if (view.diff.key === key && view.diff.error) {
    box.innerHTML = '<p class="placeholder">' + esc(view.diff.error) + "</p>";
    return;
  }
  if (view.diff.key === key && view.diff.data) {
    box.innerHTML = draw(view.diff.data);
    return;
  }
  box.innerHTML = '<p class="placeholder">Loading</p>';
  view.diff = {key, data: null, error: null};
  fetch().then((data) => { if (view.diff.key === key) view.diff.data = data; },
    (e) => { if (view.diff.key === key) view.diff.error = e.message; })
    .then(() => { view.diffDrawn = null; renderDiffColumn(); });
}

// Before a patch exists: the prompt for a chat, its reply, or the agent.
function produceSteps(t, number) {
  const box = document.createElement("div");
  box.className = "produce";
  box.innerHTML = '<div class="step"><h3><span>1</span> Copy the prompt into a chat</h3>'
    + '<p class="hint">TASK.md, BREAKDOWN.md, NOTES.md and the files they name, with the '
    + "reply format.</p></div>"
    + '<div class="step"><h3><span>2</span> <label for="reply-text">Paste the chat\'s reply'
    + '</label></h3><p class="hint">A commit message line starting <code>' + esc(t.id)
    + "</code>, then the diff.</p>"
    + '<textarea id="reply-text" class="editor" rows="10" spellcheck="false"></textarea>'
    + '<p id="reply-error" class="field-error" hidden></p></div>';
  const copy = button("Copy prompt", false, () => copyPrompt(() => api.genPatch(t.id, {prompt: true})));
  box.querySelector(".step").append(copy);
  const reply = box.querySelector("#reply-text");
  reply.value = view.drafts[t.id] || "";
  reply.addEventListener("input", () => {
    view.drafts[t.id] = reply.value;
    box.querySelector("#reply-error").hidden = true;
  });
  const add = button("Add patch", true, () => {
    if (!reply.value.trim()) {
      const error = box.querySelector("#reply-error");
      error.textContent = "Paste the reply first.";
      error.hidden = false;
      return;
    }
    taskStep(t.id, "Adding the patch for " + number, () => api.genPatch(t.id, {reply: reply.value}), (d) => {
      delete view.drafts[t.id];
      return "Patch from the reply for " + number + ": " + d.commit_msg;
    });
  });
  box.querySelectorAll(".step")[1].append(add);
  const agent = document.createElement("div");
  agent.className = "agent";
  agent.append(Object.assign(document.createElement("span"),
    {className: "hint", textContent: "Or with the configured agent"}),
  button("Gen patch", true, () => taskStep(t.id, "Generating the patch for " + number,
    () => api.genPatch(t.id), (d) => "Patch generated for " + number + ": " + d.commit_msg)));
  box.append(agent);
  for (const b of box.querySelectorAll("button")) b.disabled = view.busy;
  return box;
}

// A patch in development or testing: the steps on it.
function patchSteps(t, number) {
  const steps = document.createElement("div");
  steps.className = "actions col-foot";
  const offer = (label, states, call, done, quiet) => {
    if (!states.includes(t.state)) return;
    const b = button(label, quiet, () => taskStep(t.id, label + " " + number, () => call(t.id), done));
    b.disabled = view.busy;
    steps.append(b);
  };
  offer("Apply", ["development"], api.applyPatch, () => "Applied " + number + ".");
  offer("Accept", ["development", "testing"], api.acceptPatch, (d) => "Accepted: " + d.commit);
  offer("Reject", ["testing"], api.rejectPatch, () => "Rejected " + number + ".", true);
  offer("Drop", ["development"], api.dropPatch, () => "Dropped the patch for " + number + ".", true);
  return steps;
}
