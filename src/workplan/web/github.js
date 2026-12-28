// The github.com provider: a public repository, read through GitHub's API and
// its raw files, with no token. It reads what PROTOCOL.md defines as text:
// the task lines of WORKPLAN.md, the task id lines of commit messages, which
// TASK.md files exist, and the items of BACKLOG.md. What the library parses
// (goals, effects, trailers, depends) is null; patches are working files of a
// clone, so the states that need one never occur.
//
//   ?host=github.com&repo=OWNER/NAME[&branch=BRANCH]
//
// branch is the parent branch; without it, the repository's default branch.
// Without a token GitHub allows 60 API calls an hour from one address, and
// limits the files of raw.githubusercontent.com separately. After a limit,
// nothing is sent to that host until the limit ends. Replies and files
// named by a commit are kept for the browser session.

"use strict";

function githubProvider(query) {
  const repo = query.get("repo") || "";
  const ok = /^[\w.-]+\/[\w.-]+$/.test(repo);
  const API = "https://api.github.com/repos/" + repo;
  const RAW = "https://raw.githubusercontent.com/" + repo + "/";
  const ID = /^[A-Za-z0-9._-]+$/;
  const TASK_LINE = /^([A-Za-z0-9._-]+)\/(\d{4}) /gm;
  const STATES = ["unspecified", "refinement", "complete", "merged", "dropped", "unknown"];
  const PAGES = 5;
  const fixed = /^[0-9a-f]{40}/;   // a URL named by commits does not change

  const branch = query.get("branch") || "";   // GitHub lists the default branch for ""
  const from = branch || "the default branch";
  let loading = null;
  const workplanReads = {};
  const commits = {};   // task id -> the commit that holds it
  const limits = {};    // host -> when its rate limit ends, in ms

  function remember(url) {
    try { return JSON.parse(sessionStorage.getItem("wp " + url)); } catch (e) { return null; }
  }
  function keep(url, value) {
    try { sessionStorage.setItem("wp " + url, JSON.stringify(value)); } catch (e) { /* full */ }
  }

  // When the limit in a reply ends, in ms, or 0 for a reply that is not one.
  function limitEnd(response) {
    const wait = Number(response.headers.get("retry-after"));
    const spent = response.headers.get("x-ratelimit-remaining") === "0";
    if (response.status !== 429 && !(response.status === 403 && (wait || spent))) return 0;
    if (wait) return Date.now() + 1000 * wait;
    const reset = spent && 1000 * Number(response.headers.get("x-ratelimit-reset"));
    return reset || Date.now() + 60000;
  }

  // Every request goes through here; a limited host is sent nothing.
  async function send(url, options) {
    const host = new URL(url).host;
    const refuse = () => {
      throw new Error("GitHub limits requests from this address. Nothing more is sent to "
        + host + " until " + new Date(limits[host]).toLocaleTimeString() + ".");
    };
    limits[host] = limits[host] || remember("limit " + host) || 0;
    if (Date.now() < limits[host]) refuse();
    const response = await fetch(url, options);
    const end = limitEnd(response);
    if (end) {
      limits[host] = end;
      keep("limit " + host, end);
      refuse();
    }
    return response;
  }

  async function get(path, diff) {
    const url = API + path + (diff ? " diff" : "");
    const shaped = fixed.test(path.split("/").pop() || "") || path.startsWith("/compare/");
    if (shaped) {
      const kept = remember(url);
      if (kept !== null) return kept;
    }
    const response = await send(API + path,
      {headers: {Accept: diff ? "application/vnd.github.diff" : "application/vnd.github+json"}});
    if (!response.ok) {
      let message = response.statusText;
      try { message = (await response.json()).message || message; } catch (e) { /* not JSON */ }
      throw new Error("github.com " + repo + ": " + message + " (" + response.status + ")");
    }
    const value = diff ? await response.text() : await response.json();
    if (shaped) keep(url, value);
    return value;
  }

  // A file's text, or "" when the commit does not hold it.
  async function raw(ref, path) {
    const url = RAW + ref + "/" + path;
    const kept = remember(url);
    if (kept !== null) return kept;
    const response = await send(url);
    if (response.status === 404) return "";
    if (!response.ok) throw new Error("github.com " + repo + ": " + path + " (" + response.status + ")");
    const text = await response.text();
    keep(url, text);
    return text;
  }

  const lines = (messages) => {
    const found = {};
    for (const [sha, message] of messages) {
      const subject = message.split("\n")[0];
      for (const m of message.matchAll(TASK_LINE)) {
        const tid = m[1] + "/" + m[2];
        if (!(tid in found)) found[tid] = {sha, detail: sha.slice(0, 7) + " " + subject};
      }
    }
    return found;
  };

  // The parent branch as read once: its head, tree, task id lines and
  // squash commits; the open workplans and the claimed tasks.
  function load() {
    if (loading) return loading;
    loading = (async () => {
      if (!ok) throw new Error("repo must be OWNER/NAME");
      const messages = [];
      let head = null;
      let paths = null;
      for (let page = 1; page <= PAGES; page++) {
        const commits = await get("/commits?per_page=100&page=" + page
          + (branch ? "&sha=" + encodeURIComponent(branch) : ""));
        if (!head && commits.length) {
          head = commits[0].sha;
          paths = await tree(head);
        }
        messages.push(...commits.map((c) => [c.sha, c.commit.message]));
        const merged = squashes(messages);
        const waiting = [...paths.keys()].some((id) => !(id in merged));
        if (commits.length < 100 || !waiting) break;
      }
      if (!head) throw new Error("github.com " + repo + ": no commits on " + from);
      const open = {}, claims = new Set();
      for (const r of await get("/git/matching-refs/heads/workplan/")) {
        const m = r.ref.match(/^refs\/heads\/workplan\/([^/]+)\/(definition|task\/(\d{4}))$/);
        if (!m || !ID.test(m[1])) continue;
        if (m[2] === "definition") open[m[1]] = r.object.sha;
        else claims.add(m[1] + "/" + m[3]);
      }
      return {head, paths, merged: squashes(messages), done: lines(messages), open, claims};
    })();
    loading.catch(() => { loading = null; });
    return loading;
  }

  // workplan id -> the paths under workplans/<id>/, from one tree.
  async function tree(sha) {
    const found = await get("/git/trees/" + sha + "?recursive=1");
    const paths = new Map();
    for (const e of found.tree) {
      const m = e.path.match(/^workplans\/([^/]+)\/(.+)$/);
      if (!m || !ID.test(m[1]) || e.type !== "blob") continue;
      if (!paths.has(m[1])) paths.set(m[1], new Set());
      paths.get(m[1]).add(m[2]);
    }
    for (const [id, files] of paths) if (!files.has("WORKPLAN.md")) paths.delete(id);
    return paths;
  }

  // workplan id -> its squash commit, newest first, from Workplan trailers.
  function squashes(messages) {
    const found = {};
    for (const [sha, message] of messages) {
      const m = message.match(/^Workplan: workplans\/([^/\s]+)\/WORKPLAN\.md\s*$/m);
      if (m && ID.test(m[1]) && !(m[1] in found)) found[m[1]] = sha;
    }
    return found;
  }

  // One workplan as read: its ref, WORKPLAN.md, files and states.
  function readWorkplan(id) {
    if (workplanReads[id]) return workplanReads[id];
    workplanReads[id] = (async () => {
      const r = await load();
      if (!ID.test(id)) throw new Error("no workplan " + id);
      const sha = r.open[id];
      const ref = sha || r.head;
      const files = sha ? (await tree(sha)).get(id) : r.paths.get(id);
      if (!files) throw new Error("no workplan " + id + " on " + (sha ? "its branch" : from));
      const text = await raw(ref, "workplans/" + id + "/WORKPLAN.md");
      const complete = sha
        ? lines((await get("/compare/" + r.head + "..." + sha)).commits.map((c) => [c.sha, c.commit.message]))
        : {};
      const listed = (name) => {
        const part = text.split(/^## /m).find((p) => p.startsWith(name + "\n")) || "";
        return [...part.matchAll(/^(\d{4})\s+(.*)$/gm)].map((m) => [m[1], m[2].trim()]);
      };
      const dropped = new Set(listed("Dropped").map(([n]) => n));
      const tasks = [...listed("Tasks"), ...listed("Dropped")].map(([n, title]) => {
        const tid = id + "/" + n;
        let state = "unknown", detail = "", commit = null;
        if (tid in r.done) [state, {detail, sha: commit}] = ["merged", r.done[tid]];
        else if (tid in complete) [state, {detail, sha: commit}] = ["complete", complete[tid]];
        else if (dropped.has(n)) state = "dropped";
        else if (files.has(n + "/TASK.md")) state = "refinement";
        else state = "unspecified";
        if (r.claims.has(tid) && ["unspecified", "refinement"].includes(state)) detail = "claimed";
        commits[tid] = commit;
        return {id: tid, title, state, detail, depends: null, effects: null, trailers: null};
      });
      const title = (text.match(/^# Workplan \S+: (.*)$/m) || [null, id])[1].trim();
      return {id, ref, sha, files, text, tasks, title};
    })();
    workplanReads[id].catch(() => { delete workplanReads[id]; });
    return workplanReads[id];
  }

  function status(w) {
    return {
      workplan: w.id, title: w.title, goal: null, branch: "workplan/" + w.id + "/definition",
      source: "github.com", editable: false, tasks: w.tasks, next: null,
      remote: null, ahead: null, behind: null,
    };
  }

  async function task(tid) {
    const [id, n] = tid.split("/");
    const w = await readWorkplan(id);
    const t = w.tasks.find((x) => x.id === tid);
    if (!t) throw new Error("no task " + tid);
    return {w, t, n};
  }

  const slug = (title) => title.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-+|-+$/g, "");

  async function backlog() {
    const r = await load();
    const text = await raw(r.head, "workplans/BACKLOG.md");
    return text.split(/^(?=## )/m).slice(1).map((block) => {
      const title = block.split("\n")[0].slice(3).trim();
      return {name: slug(title), title, text: block.trimEnd() + "\n",
              goal: null, tasks: null, depends: null, trailers: null};
    });
  }

  const readOnly = () => Promise.reject(new Error("read-only: " + repo + " on github.com"));

  return {
    host: "github.com",
    label: "github.com/" + repo + (query.get("branch") ? " at " + query.get("branch") : ""),
    name: ok ? repo : null,
    ready: ok,
    notReady: "Name a public repository: ?host=github.com&repo=OWNER/NAME.",
    capabilities: {write: false, refresh: 0, states: STATES},

    async listWorkplan() {
      const r = await load();
      const ids = new Set([...r.paths.keys(), ...Object.keys(r.open)]);
      const merged = Object.keys(r.merged).filter((id) => ids.has(id) && !r.open[id]).reverse();
      const rest = [...ids].filter((id) => !merged.includes(id)).sort();
      return [...merged, ...rest].map((id) => ({
        id, title: null, branch: "workplan/" + id + "/definition", source: "github.com",
        current: false, editable: false,
        merged: merged.includes(id) ? r.merged[id].slice(0, 7) : null,
      }));
    },
    async showWorkplan(id) {
      const w = await readWorkplan(id);
      return {...status(w), text: w.text};
    },
    async listTask(id) {
      return status(await readWorkplan(id));
    },
    async showWorkplanDiff(id) {
      const r = await load();
      const w = await readWorkplan(id);
      // A squash commit without a Workplan trailer is the one holding the task lines.
      const held = w.tasks.find((t) => t.state === "merged");
      const squash = r.merged[id] || (held && commits[held.id]);
      const diff = w.sha ? await get("/compare/" + r.head + "..." + w.sha, true)
        : squash ? await get("/commits/" + squash, true) : "";
      return {workplan: id, diff};
    },
    async showTask(tid) {
      const {w, t, n} = await task(tid);
      const documents = {};
      for (const name of ["TASK.md", "BREAKDOWN.md", "NOTES.md"]) {
        documents[name] = w.files.has(n + "/" + name)
          ? await raw(w.ref, "workplans/" + w.id + "/" + n + "/" + name) : "";
      }
      return {...t, documents, editable: false};
    },
    async showPatch(tid) {
      const {t} = await task(tid);
      if (!["complete", "merged"].includes(t.state)) {
        throw new Error("No patch: patches are working files of a clone.");
      }
      return {task: tid, state: t.state, title: t.title, commit_msg: t.detail, depends: null,
              stat: null, text: await get("/commits/" + commits[tid], true)};
    },
    listBacklog: backlog,
    async showBacklog(name) {
      const item = (await backlog()).find((i) => i.name === name);
      if (!item) throw new Error("no item " + name + " in BACKLOG.md");
      return item;
    },

    addWorkplan: readOnly, editWorkplan: readOnly, mergeWorkplan: readOnly,
    mergeMessage: readOnly, addTask: readOnly, genTask: readOnly, dropTask: readOnly,
    editTask: readOnly, genPatch: readOnly, applyPatch: readOnly, acceptPatch: readOnly,
    rejectPatch: readOnly,
  };
}
