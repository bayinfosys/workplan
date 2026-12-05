// workplan serve: one function per command the page uses, each calling
// the command's route (see registry.py). The token comes from the page's
// address, as workplan serve printed it.

"use strict";

const api = (() => {
  const token = new URLSearchParams(location.search).get("token") || "";
  const one = encodeURIComponent;
  const task = (id) => id.split("/").map(one).join("/");

  async function request(method, path, body) {
    const response = await fetch(path, {
      method,
      headers: {"X-Workplan-Token": token, "Content-Type": "application/json"},
      body: body === undefined ? undefined : JSON.stringify(body),
    });
    let reply = {};
    try { reply = await response.json(); } catch (e) { reply = {error: response.statusText}; }
    if (!response.ok) throw new Error(reply.error || response.statusText);
    return reply.data;
  }

  return {
    token,

    listWorkplan: () => request("GET", "/api/workplan"),
    showWorkplan: (id) => request("GET", "/api/workplan/" + one(id)),
    showWorkplanDiff: (id) => request("GET", "/api/workplan/" + one(id) + "?diff=true"),
    addWorkplan: (fields) => request("POST", "/api/workplan", fields),
    editWorkplan: (id, text) => request("PUT", "/api/workplan/" + one(id), {text}),
    mergeWorkplan: (id, message) =>
      request("POST", "/api/workplan/" + one(id) + "/merge", {message}),
    mergeMessage: (id) => request("POST", "/api/workplan/" + one(id) + "/merge", {show: true}),

    listTask: (id) => request("GET", "/api/workplan/" + one(id) + "/task"),
    showTask: (id) => request("GET", "/api/task/" + task(id)),
    addTask: (id, title, depend) =>
      request("POST", "/api/workplan/" + one(id) + "/task", {title, depend}),
    // The gen routes: the agent, or {prompt: true} for a chat's prompt, or
    // {reply} for a chat's reply.
    genTask: (id, options = {}) =>
      request("POST", "/api/workplan/" + one(id) + "/task/gen", options),
    dropTask: (id) => request("DELETE", "/api/task/" + task(id)),
    editTask: (id, doc, text) => request("PUT", "/api/task/" + task(id) + "/" + one(doc), {text}),

    listBacklog: () => request("GET", "/api/backlog"),
    showBacklog: (name) => request("GET", "/api/backlog/" + one(name)),

    showPatch: (id) => request("GET", "/api/task/" + task(id) + "/patch"),
    genPatch: (id, options = {}) =>
      request("POST", "/api/task/" + task(id) + "/patch/gen", options),
    applyPatch: (id) => request("POST", "/api/task/" + task(id) + "/patch/apply", {}),
    acceptPatch: (id) => request("POST", "/api/task/" + task(id) + "/patch/accept", {}),
    dropPatch: (id) => request("DELETE", "/api/task/" + task(id) + "/patch"),
    rejectPatch: (id) => request("POST", "/api/task/" + task(id) + "/patch/reject", {}),
  };
})();
