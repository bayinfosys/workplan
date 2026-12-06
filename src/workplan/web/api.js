// The page's provider: one object, chosen by the page's address, that every
// view reads and writes through. host defaults to localhost, which is wp serve.
//
//   ?token=T                                localhost: wp serve
//   ?host=github.com&repo=OWNER/NAME        a public repository on GitHub
//   ?host=github.com&repo=OWNER/NAME&branch=B   its parent branch B
//
// Every provider has the members below and returns the shapes below. A
// field a provider cannot know is null; [] and "" mean none.
//
//   host, label             where the data comes from, for notices
//   name                    the repository's name for the header, or null
//   ready, notReady         whether it can answer, and the notice when not
//   capabilities            {write: bool, refresh: ms or 0,
//                            states: [state, ...] or null for all}
//
//   listWorkplan()          [{id, title | null, branch, source, current,
//                             editable, merged: commit | null}]
//   showWorkplan(id)        {workplan, title, goal | null, branch, source,
//                            editable, tasks: [Task], next: [...] | null,
//                            remote | null, ahead | null, behind | null, text}
//   listTask(id)            as showWorkplan, without text
//   showWorkplanDiff(id)    {diff}
//   showTask(id)            Task and {documents: {"TASK.md", "BREAKDOWN.md",
//                            "NOTES.md"}, editable}
//   showPatch(id)           {task, state, title, commit_msg | null,
//                            depends | null, stat | null, text}
//   listBacklog()           [Item]
//   showBacklog(name)       Item
//
//   Task: {id, title, state, detail, depends | null, effects | null,
//          trailers | null}
//   Item: {name, title, text, goal | null, tasks | null, depends | null,
//          trailers | null}
//
// The writes reject when capabilities.write is false: addWorkplan,
// editWorkplan, mergeWorkplan, mergeMessage, addTask, genTask, dropTask,
// editTask, genPatch, applyPatch, acceptPatch, rejectPatch.

"use strict";

const PROVIDERS = {
  localhost: localProvider,
  "github.com": githubProvider,
};

function noProvider(host) {
  const refuse = () => Promise.reject(new Error("no provider for " + host));
  const provider = {
    host, label: host, name: null, ready: false, notReady: "No provider for host " + host + ".",
    capabilities: {write: false, refresh: 0, states: null},
  };
  for (const name of ["listWorkplan", "showWorkplan", "showWorkplanDiff", "listTask", "showTask",
    "showPatch", "listBacklog", "showBacklog", "addWorkplan", "editWorkplan", "mergeWorkplan",
    "mergeMessage", "addTask", "genTask", "dropTask", "editTask", "genPatch", "applyPatch",
    "acceptPatch", "rejectPatch"]) provider[name] = refuse;
  return provider;
}

const api = (() => {
  const query = new URLSearchParams(location.search);
  const host = query.get("host") || "localhost";
  return Object.hasOwn(PROVIDERS, host) ? PROVIDERS[host](query) : noProvider(host);
})();
