import test from "node:test";
import assert from "node:assert/strict";

import {
  buildConstellation,
  positionNodes,
  seedUnit,
  simulate,
} from "../console/dist/graph.js";
import { api, projectQuery } from "../console/dist/api.js";
import { buildModuleLayout } from "../console/dist/module-layout.js";
import { groupBoardRows } from "../console/dist/views/board.js";
import { mountConstellation } from "../console/dist/views/constellation-view.js";
import { renderModules } from "../console/dist/views/modules.js";

const ROLES = [
  { id: "analyst", name: "Mary", icon: "📊", title: "Business Analyst" },
  { id: "dev", name: "Amelia", icon: "💻", title: "Senior Software Engineer" },
];

const LOGS = [
  { id: 1, role_id: "analyst", date: "2026-10-27", summary: "one", files: ["a.ts"], commit_hash: null },
  { id: 2, role_id: "analyst", date: "2026-10-27", summary: "two", files: ["a.ts"], commit_hash: null },
  { id: 3, role_id: "dev", date: "2026-10-26", summary: "three", files: [], commit_hash: null },
];

test("seedUnit is deterministic and stays in [0, 1)", () => {
  assert.equal(seedUnit("log:1"), seedUnit("log:1"));
  assert.notEqual(seedUnit("log:1"), seedUnit("log:2"));
  for (const key of ["a", "log:1", "role:dev", "a-very-long-module/path.py"]) {
    const value = seedUnit(key);
    assert.ok(value >= 0 && value < 1, `${key} -> ${value}`);
  }
});

test("constellation keeps role hubs, role links, and shared-file links", () => {
  const graph = buildConstellation(LOGS, ROLES);
  assert.equal(graph.nodes.length, 5);
  assert.equal(graph.nodes.filter((node) => node.kind === "role").length, 2);

  const kinds = graph.links.map((link) => link.kind);
  assert.equal(kinds.filter((kind) => kind === "role").length, 3);
  assert.equal(kinds.filter((kind) => kind === "file").length, 1);
  assert.equal(kinds.filter((kind) => kind === "date").length, 0);

  const paired = graph.links.filter(
    (link) => link.source === "log:1" && link.target === "log:2",
  );
  assert.equal(paired.length, 1);
});

test("constellation layout is deterministic and inside the canvas", () => {
  const graph = buildConstellation(LOGS, ROLES);
  positionNodes(graph.nodes, 900, 600);
  simulate(graph.nodes, graph.links, 900, 600, 80);

  for (const node of graph.nodes) {
    assert.ok(node.x >= 0 && node.x <= 900, `${node.id}.x=${node.x}`);
    assert.ok(node.y >= 0 && node.y <= 600, `${node.id}.y=${node.y}`);
  }

  const first = graph.nodes.map((node) => `${node.id}:${node.x.toFixed(3)}`).join("|");
  const again = buildConstellation(LOGS, ROLES);
  positionNodes(again.nodes, 900, 600);
  simulate(again.nodes, again.links, 900, 600, 80);
  const second = again.nodes.map((node) => `${node.id}:${node.x.toFixed(3)}`).join("|");
  assert.equal(first, second);
});

test("module layout groups communities and keeps isolated modules aside", () => {
  const modules = [
    { module: "app/a.py", purpose: "a", community: 0, rank: 0.4, degree: 2, isolated: 0, path: "app/a.py" },
    { module: "app/b.py", purpose: "b", community: 0, rank: 0.2, degree: 1, isolated: 0, path: "app/b.py" },
    { module: "app/c.py", purpose: "c", community: 1, rank: 0.3, degree: 3, isolated: 0, path: "app/c.py" },
    { module: "app/alone.py", purpose: "alone", community: null, rank: 0, degree: 0, isolated: 1, path: "app/alone.py" },
  ];

  const layout = buildModuleLayout(modules, 1200, 700);
  assert.equal(layout.nodes.length, 3);
  assert.equal(layout.hulls.length, 2);
  assert.equal(layout.isolated.length, 1);
  assert.equal(layout.isolated[0].module, "app/alone.py");
});

test("board grouping builds four columns in status order and keeps row order", () => {
  const rows = [
    { id: "K1", task: "one", status: "doing", spec: "", updated: "2026-10-28T00:00:00", note: "" },
    { id: "K2", task: "two", status: "backlog", spec: "", updated: "2026-10-28T00:00:00", note: "" },
    { id: "K3", task: "three", status: "doing", spec: "", updated: "2026-10-28T00:00:00", note: "" },
    { id: "K4", task: "four", status: "done", spec: "", updated: "2026-10-28T00:00:00", note: "" },
    { id: "K5", task: "five", status: "archived", spec: "", updated: "2026-10-28T00:00:00", note: "" },
    { id: "K6", task: "six", status: "blocked", spec: "", updated: "2026-10-28T00:00:00", note: "" },
  ];

  const columns = groupBoardRows(rows);
  assert.deepEqual(
    columns.map((column) => column.status),
    ["backlog", "doing", "blocked", "done"],
  );
  assert.deepEqual(
    columns.map((column) => column.rows.map((row) => row.id)),
    [["K2"], ["K1", "K3"], ["K6"], ["K4"]],
  );
});

test("board grouping on an empty board yields four empty columns", () => {
  const columns = groupBoardRows([]);
  assert.equal(columns.length, 4);
  for (const column of columns) assert.equal(column.rows.length, 0);
});

test("projectQuery adds or extends the project parameter and encodes the id", () => {
  assert.equal(projectQuery("/api/roles", "alpha"), "/api/roles?project=alpha");
  assert.equal(
    projectQuery("/api/board?x=1", "alpha"),
    "/api/board?x=1&project=alpha",
  );
  assert.equal(
    projectQuery("/api/worklogs?role_id=a%20b", "my project"),
    "/api/worklogs?role_id=a%20b&project=my%20project",
  );
  assert.equal(projectQuery("/api/roles", null), "/api/roles");
  assert.equal(projectQuery("/api/roles", ""), "/api/roles");
});

test("F44: structured API refusal details survive without truncation", async (t) => {
  const refusal = {
    detail: {
      reason: "OSP_EVIDENCE_GATE",
      missing: Array.from(
        { length: 8 },
        (_, index) => `criterion ${index + 1}: complete the required verification evidence`,
      ),
    },
  };
  const body = JSON.stringify(refusal);
  const prefix = "409 /api/projects — ";
  assert.ok(body.length > 240);

  const savedFetch = Object.getOwnPropertyDescriptor(globalThis, "fetch");
  Object.defineProperty(globalThis, "fetch", {
    configurable: true,
    writable: true,
    value: async () => ({ ok: false, status: 409, text: async () => body }),
  });
  t.after(() => {
    if (savedFetch) Object.defineProperty(globalThis, "fetch", savedFetch);
    else delete globalThis.fetch;
  });

  await assert.rejects(api.projects(), (error) => {
    assert.ok(error instanceof Error);
    assert.equal(error.message, `${prefix}${body}`);
    assert.deepEqual(JSON.parse(error.message.slice(prefix.length)), refusal);
    return true;
  });
});

class FakeElement {
  constructor(tagName) {
    this.tagName = tagName.toUpperCase();
    this.children = [];
    this.dataset = {};
    this.style = { setProperty: () => {} };
    this.classes = new Set();
    this.classList = {
      add: (...names) => names.forEach((name) => this.classes.add(name)),
      remove: (...names) => names.forEach((name) => this.classes.delete(name)),
      toggle: (name) => this.classes.has(name)
        ? this.classes.delete(name)
        : this.classes.add(name),
      contains: (name) => this.classes.has(name),
    };
    this.listeners = new Map();
    this.capturedPointers = new Set();
    this.releasedPointers = [];
    this.translateCalls = [];
    this.textCalls = [];
    this.drawCalls = 0;
    this.context = null;
    this.value = "";
    this._text = "";
  }

  set className(value) {
    this.classes = new Set(String(value).split(/\s+/).filter(Boolean));
  }

  get className() {
    return [...this.classes].join(" ");
  }

  append(...nodes) {
    this.children.push(...nodes);
  }

  get childNodes() {
    return this.children;
  }

  replaceChildren(...nodes) {
    this._text = "";
    this.children = [];
    this.append(...nodes);
  }

  set textContent(value) {
    this._text = String(value);
    this.children = [];
  }

  get textContent() {
    return this._text + this.children.map((node) => node.textContent).join("");
  }

  querySelectorAll() {
    return [];
  }

  querySelector(selector) {
    const match = selector.match(/^\[data-role="(.+)"\]$/);
    const matches = match
      ? this.dataset.role === match[1]
      : this.tagName === selector.toUpperCase();
    if (matches) return this;
    for (const child of this.children) {
      const found = child.querySelector(selector);
      if (found) return found;
    }
    return null;
  }

  addEventListener(type, listener) {
    this.listeners.set(type, listener);
  }

  removeEventListener(type) {
    this.listeners.delete(type);
  }

  setPointerCapture(pointerId) {
    this.capturedPointers.add(pointerId);
  }

  hasPointerCapture(pointerId) {
    return this.capturedPointers.has(pointerId);
  }

  releasePointerCapture(pointerId) {
    if (!this.hasPointerCapture(pointerId)) throw new Error("pointer is not captured");
    this.capturedPointers.delete(pointerId);
    this.releasedPointers.push(pointerId);
  }

  getBoundingClientRect() {
    return { left: 0, top: 0, width: 900, height: 600 };
  }

  getContext() {
    if (!this.context) {
      const target = {};
      this.context = new Proxy(target, {
        get: (object, property) => {
          if (property === "measureText") {
            return (text) => ({ width: String(text).length * 6 });
          }
          if (property === "translate") {
            return (x, y) => this.translateCalls.push([x, y]);
          }
          if (property === "fillText") {
            return (text) => this.textCalls.push(String(text));
          }
          if (property === "clearRect") {
            return () => {
              this.drawCalls += 1;
              this.textCalls.length = 0;
            };
          }
          if (property in object) return object[property];
          return () => {};
        },
      });
    }
    return this.context;
  }
}

function deferredResponse() {
  let resolve;
  let reject;
  const promise = new Promise((resolvePromise, rejectPromise) => {
    resolve = resolvePromise;
    reject = rejectPromise;
  });
  return {
    promise,
    resolve(body) {
      resolve({
        ok: true,
        status: 200,
        json: async () => body,
        text: async () => JSON.stringify(body),
      });
    },
    reject(error) {
      reject(error);
    },
  };
}

async function waitFor(condition, message) {
  for (let attempt = 0; attempt < 50; attempt += 1) {
    if (condition()) return;
    await new Promise((resolve) => setImmediate(resolve));
  }
  assert.fail(message);
}

async function startConsole(t, hash, { deferredHealth = false } = {}) {
  const elements = new Map(
    ["view", "tabs", "project", "status-dot", "status-text", "banner", "tooltip"].map(
      (id) => [id, new FakeElement("div")],
    ),
  );
  const windowListeners = new Map();
  const requests = [];
  const healthRequests = [];
  let healthInterval;
  const savedGlobals = new Map();
  const globals = {
    document: {
      getElementById: (id) => elements.get(id) ?? null,
      createElement: (tagName) => new FakeElement(tagName),
    },
    window: {
      location: { hash },
      addEventListener: (type, listener) => windowListeners.set(type, listener),
      setInterval: (callback) => {
        healthInterval = callback;
        return 1;
      },
      setTimeout: () => 1,
      clearTimeout: () => {},
    },
    localStorage: {
      getItem: () => null,
      setItem: () => {},
    },
    fetch: (path) => {
      if (path.startsWith("/api/health")) {
        if (deferredHealth) {
          const request = deferredResponse();
          healthRequests.push(request);
          return request.promise;
        }
        return Promise.resolve({
          ok: true,
          json: async () => ({ version: "test", db: "test-db" }),
        });
      }
      if (path === "/api/projects") {
        return Promise.resolve({
          ok: true,
          json: async () => [
            { id: "alpha", name: "Alpha", root: "/alpha", missing: false },
            { id: "beta", name: "Beta", root: "/beta", missing: false },
          ],
        });
      }
      const request = deferredResponse();
      requests.push({ path, ...request });
      return request.promise;
    },
  };
  for (const [key, value] of Object.entries(globals)) {
    savedGlobals.set(key, Object.getOwnPropertyDescriptor(globalThis, key));
    Object.defineProperty(globalThis, key, { configurable: true, writable: true, value });
  }
  t.after(() => {
    for (const [key, descriptor] of savedGlobals) {
      if (descriptor) Object.defineProperty(globalThis, key, descriptor);
      else delete globalThis[key];
    }
  });

  await import(`../console/dist/main.js?f39=${Date.now()}-${Math.random()}`);
  return {
    elements,
    requests,
    healthRequests,
    pollHealth: () => healthInterval(),
    windowListeners,
    consoleWindow: globals.window,
  };
}

function requestNamed(requests, path) {
  const request = requests.find((candidate) => candidate.path === path);
  assert.ok(request, `missing request ${path}; got ${requests.map((item) => item.path).join(", ")}`);
  return request;
}

function resolveWorklogs(requests, project, summary) {
  requestNamed(requests, `/api/roles?project=${project}`).resolve([
    { id: "dev", name: "Developer", icon: "D", title: "Engineer" },
  ]);
  requestNamed(
    requests,
    `/api/worklogs?limit=200&offset=0&project=${project}`,
  ).resolve([
    { id: 1, role_id: "dev", date: "2026-10-31", summary, files: [], commit_hash: null },
  ]);
}

test("F39: stale worklogs cannot overwrite a newer project", async (t) => {
  const { elements, requests } = await startConsole(t, "#logs");
  const view = elements.get("view");
  await waitFor(
    () => requests.some((request) => request.path.includes("project=alpha")),
    "initial project worklogs were not requested",
  );

  elements.get("project").value = "beta";
  elements.get("project").listeners.get("change")();
  await waitFor(
    () => requests.some((request) => request.path.includes("project=beta")),
    "new project worklogs were not requested",
  );
  resolveWorklogs(requests, "beta", "new project log");
  await waitFor(
    () => view.textContent.includes("new project log"),
    "new project worklogs did not render",
  );

  resolveWorklogs(requests, "alpha", "stale project log");
  await new Promise((resolve) => setImmediate(resolve));
  assert.match(view.textContent, /new project log/);
  assert.doesNotMatch(view.textContent, /stale project log/);
});

test("F39: stale worklogs cannot overwrite a newer tab", async (t) => {
  const { elements, requests, windowListeners, consoleWindow } = await startConsole(t, "#logs");
  const view = elements.get("view");
  await waitFor(
    () => requests.some((request) => request.path.includes("project=alpha")),
    "initial tab worklogs were not requested",
  );

  consoleWindow.location.hash = "#board";
  windowListeners.get("hashchange")();
  const boardRequest = requestNamed(requests, "/api/board?project=alpha");
  boardRequest.resolve({
    rows: [
      { id: "K1", task: "new board tab", status: "doing", spec: "", updated: "", note: "" },
    ],
    counts: { backlog: 0, doing: 1, blocked: 0, done: 0 },
  });
  await waitFor(
    () => view.textContent.includes("new board tab"),
    "new board tab did not render",
  );

  resolveWorklogs(requests, "alpha", "stale tab log");
  await new Promise((resolve) => setImmediate(resolve));
  assert.match(view.textContent, /new board tab/);
  assert.doesNotMatch(view.textContent, /stale tab log/);
});

function activationBundle(role, title) {
  return {
    profile: {
      ...role,
      title,
      role: "Role",
      identity: "Identity",
      communication_style: "Direct",
      principles: [],
      activation: { prepend: [], append: [], persistent_facts: [] },
      menu: [],
    },
    worklogs: [],
    adrs: [],
    skill_md: "",
    context_excerpt: "",
  };
}

test("F40: stale role activation cannot overwrite the latest selection", async (t) => {
  const { elements, requests } = await startConsole(t, "#roles");
  const view = elements.get("view");
  await waitFor(
    () => requests.some((request) => request.path === "/api/roles?project=alpha"),
    "roles were not requested",
  );
  requestNamed(requests, "/api/roles?project=alpha").resolve(
    ROLES.map((role) => ({
      ...role,
      role: "Role",
      menu_count: 0,
      updated_at: "2026-10-31T00:00:00Z",
    })),
  );
  await waitFor(
    () => requests.some((request) => request.path === "/api/roles/analyst/activation?project=alpha"),
    "the initial role activation was not requested",
  );

  const devCard = view.querySelector('[data-role="dev"]');
  assert.ok(devCard, "the second role card did not render");
  devCard.listeners.get("click")();
  requestNamed(requests, "/api/roles/dev/activation?project=alpha").resolve(
    activationBundle(ROLES[1], "latest selection"),
  );
  await waitFor(
    () => view.textContent.includes("latest selection"),
    "the latest role activation did not render",
  );

  requestNamed(requests, "/api/roles/analyst/activation?project=alpha").resolve(
    activationBundle(ROLES[0], "stale activation"),
  );
  await new Promise((resolve) => setImmediate(resolve));
  assert.match(view.textContent, /latest selection/);
  assert.doesNotMatch(view.textContent, /stale activation/);
});

test("F41: board add completion preserves text entered while pending", async (t) => {
  const { elements, requests } = await startConsole(t, "#board");
  const view = elements.get("view");
  await waitFor(
    () => requests.some((request) => request.path === "/api/board?project=alpha"),
    "the initial board was not requested",
  );
  requestNamed(requests, "/api/board?project=alpha").resolve({
    rows: [],
    counts: { backlog: 0, doing: 0, blocked: 0, done: 0 },
  });
  await waitFor(() => view.querySelector("form"), "the board form did not render");

  const form = view.querySelector("form");
  const taskInput = form.children[0].querySelector("input");
  const specInput = form.children[1].querySelector("input");
  taskInput.value = "submitted task";
  specInput.value = "submitted spec";
  form.listeners.get("submit")({ preventDefault: () => {} });
  requestNamed(requests, "/api/board/tasks?project=alpha");

  taskInput.value = "typed while add pending";
  specInput.value = "new spec while add pending";
  requestNamed(requests, "/api/board/tasks?project=alpha").resolve({
    id: "K1",
    task: "submitted task",
    status: "backlog",
    spec: "submitted spec",
    updated: "",
    note: "",
  });
  await waitFor(
    () => requests.filter((request) => request.path === "/api/board?project=alpha").length === 2,
    "the board did not reload after adding",
  );

  assert.equal(taskInput.value, "typed while add pending");
  assert.equal(specInput.value, "new spec while add pending");
  requests.filter((request) => request.path === "/api/board?project=alpha")[1].resolve({
    rows: [],
    counts: { backlog: 0, doing: 0, blocked: 0, done: 0 },
  });
});

function findAll(root, predicate, found = []) {
  if (predicate(root)) found.push(root);
  for (const child of root.children) findAll(child, predicate, found);
  return found;
}

async function mountCanvas(t, view, moduleData = null) {
  const container = new FakeElement("div");
  const tooltip = new FakeElement("div");
  const savedGlobals = new Map();
  let resizeObserverCallback;
  const globals = {
    document: {
      getElementById: (id) => id === "tooltip" ? tooltip : null,
      createElement: (tagName) => new FakeElement(tagName),
      createTextNode: (text) => {
        const node = new FakeElement("span");
        node.textContent = text;
        return node;
      },
    },
    window: {
      devicePixelRatio: 1,
      innerWidth: 900,
      innerHeight: 600,
      requestAnimationFrame: (callback) => callback(),
      setTimeout: (callback) => {
        callback();
        return 1;
      },
      clearTimeout: () => {},
    },
    ResizeObserver: class {
      constructor(callback) {
        resizeObserverCallback = callback;
      }

      observe() {}
      disconnect() {}
    },
    fetch: async () => ({
      ok: true,
      json: async () => moduleData ?? ({
        snapshot: {
          node_count: 1,
          edge_count: 0,
          isolated_count: 0,
          generated_at: "",
          receipt: "test snapshot",
        },
        modules: [
          {
            module: "app/a.py",
            purpose: "a",
            community: 0,
            rank: 0.4,
            degree: 0,
            isolated: 0,
            path: "app/a.py",
          },
        ],
        edges: [],
      }),
    }),
  };
  for (const [key, value] of Object.entries(globals)) {
    savedGlobals.set(key, Object.getOwnPropertyDescriptor(globalThis, key));
    Object.defineProperty(globalThis, key, { configurable: true, writable: true, value });
  }
  t.after(() => {
    for (const [key, descriptor] of savedGlobals) {
      if (descriptor) Object.defineProperty(globalThis, key, descriptor);
      else delete globalThis[key];
    }
  });

  if (view === "constellation") mountConstellation(container, LOGS, ROLES);
  else await renderModules(container);
  const canvas = findAll(container, (node) => node.tagName === "CANVAS")[0];
  assert.ok(canvas, `${view} canvas did not mount`);
  canvas.triggerResize = () => resizeObserverCallback();
  return canvas;
}

for (const view of ["constellation", "modules"]) {
  for (const cancelEvent of ["pointercancel", "lostpointercapture"]) {
    test(`F45: ${view} cleans drag state on ${cancelEvent}`, async (t) => {
      const canvas = await mountCanvas(t, view);
      const point = (pointerId, clientX, clientY) => ({ pointerId, clientX, clientY });
      canvas.listeners.get("pointerdown")(point(7, 100, 100));
      canvas.listeners.get("pointermove")(point(7, 120, 130));
      assert.equal(canvas.classList.contains("dragging"), true);
      assert.equal(canvas.hasPointerCapture(7), true);
      assert.deepEqual(canvas.translateCalls.at(-1), [20, 30]);

      if (cancelEvent === "lostpointercapture") canvas.capturedPointers.delete(7);
      const cancel = canvas.listeners.get(cancelEvent);
      assert.ok(cancel, `${view} has no ${cancelEvent} listener`);
      cancel(point(7, 120, 130));

      assert.equal(canvas.classList.contains("dragging"), false);
      assert.equal(canvas.hasPointerCapture(7), false);
      assert.deepEqual(
        canvas.releasedPointers,
        cancelEvent === "pointercancel" ? [7] : [],
      );
      canvas.listeners.get("pointermove")(point(7, 200, 200));
      assert.deepEqual(
        canvas.translateCalls.at(-1),
        [20, 30],
        "a move after cancellation must not continue the old drag",
      );

      canvas.listeners.get("pointerdown")(point(8, 10, 10));
      canvas.listeners.get("pointermove")(point(8, 15, 18));
      assert.deepEqual(canvas.translateCalls.at(-1), [25, 38]);
      canvas.listeners.get("pointerup")(point(8, 15, 18));
      assert.equal(canvas.classList.contains("dragging"), false);
      assert.equal(canvas.hasPointerCapture(8), false);
    });
  }
}

for (const view of ["constellation", "modules"]) {
  test(`F46: ${view} uses cumulative displacement to distinguish drags from clicks`, async (t) => {
    const canvas = await mountCanvas(t, view);
    const point = (pointerId, clientX, clientY) => ({ pointerId, clientX, clientY });
    canvas.listeners.get("pointerdown")(point(11, 100, 100));
    for (const x of [101, 102, 103]) {
      canvas.listeners.get("pointermove")(point(11, x, 100));
    }
    assert.deepEqual(canvas.translateCalls.at(-1), [3, 0]);
    const drawsBeforeDragEnd = canvas.drawCalls;
    canvas.listeners.get("pointerup")(point(11, 103, 100));
    assert.equal(
      canvas.drawCalls,
      drawsBeforeDragEnd,
      "three sub-threshold steps form a drag, not a click",
    );

    canvas.listeners.get("pointerdown")(point(12, 200, 200));
    canvas.listeners.get("pointermove")(point(12, 201, 200));
    const drawsBeforeClickEnd = canvas.drawCalls;
    canvas.listeners.get("pointerup")(point(12, 201, 200));
    assert.equal(
      canvas.drawCalls,
      drawsBeforeClickEnd + 1,
      "a genuinely small movement keeps the original click behavior",
    );
  });
}

test("F47: module focus survives resize and unpins on the first click", async (t) => {
  const modules = [
    { module: "app/a.py", purpose: "a", community: 0, rank: 0.4, degree: 1, isolated: 0, path: "app/a.py" },
    { module: "app/b.py", purpose: "b", community: 0, rank: 0.3, degree: 1, isolated: 0, path: "app/b.py" },
    { module: "app/c.py", purpose: "c", community: 1, rank: 0.1, degree: 0, isolated: 0, path: "app/c.py" },
  ];
  const canvas = await mountCanvas(t, "modules", {
    snapshot: {
      id: 1,
      generated_at: "",
      source: "test",
      node_count: 3,
      edge_count: 1,
      isolated_count: 0,
      receipt: "test snapshot",
    },
    modules,
    edges: [{ source: "app/a.py", target: "app/b.py" }],
  });
  const target = buildModuleLayout(modules, 900, 600).nodes.find(
    (point) => point.module.module === "app/a.py",
  );
  assert.ok(target);
  const point = (pointerId) => ({
    pointerId,
    clientX: target.x,
    clientY: target.y,
  });
  const click = (pointerId) => {
    canvas.listeners.get("pointerdown")(point(pointerId));
    canvas.listeners.get("pointerup")(point(pointerId));
  };

  assert.ok(canvas.textCalls.includes("c.py"), "the unfocused graph draws every module");
  click(21);
  assert.ok(!canvas.textCalls.includes("c.py"), "the first click pins the module focus");

  canvas.triggerResize();
  assert.ok(!canvas.textCalls.includes("c.py"), "resize preserves the module focus");

  click(22);
  assert.ok(
    canvas.textCalls.includes("c.py"),
    "the first click on the focused module after resize unpins it",
  );
});

test("F48: health polling applies only the latest result and recovers after failure", async (t) => {
  const { elements, healthRequests, pollHealth } = await startConsole(
    t,
    "#logs",
    { deferredHealth: true },
  );
  const statusDot = elements.get("status-dot");
  const statusText = elements.get("status-text");
  assert.equal(healthRequests.length, 1);
  healthRequests[0].resolve({ version: "initial", db: "initial-db" });
  await waitFor(
    () => statusText.textContent === "ok · vinitial",
    "the initial health response did not render",
  );

  pollHealth();
  pollHealth();
  assert.equal(healthRequests.length, 3, "the timer did not start both overlapping polls");
  healthRequests[2].reject(new Error("latest poll failed"));
  await waitFor(
    () => statusText.textContent === "server offline",
    "the latest failed poll did not render",
  );

  healthRequests[1].resolve({ version: "stale", db: "stale-db" });
  await new Promise((resolve) => setImmediate(resolve));
  assert.equal(statusText.textContent, "server offline");
  assert.equal(statusText.title, "Start it with: node scripts/roleloader.mjs serve");
  assert.equal(statusDot.className, "status-dot bad");

  pollHealth();
  assert.equal(healthRequests.length, 4, "polling did not continue after a failure");
  healthRequests[3].resolve({ version: "recovered", db: "recovered-db" });
  await waitFor(
    () => statusText.textContent === "ok · vrecovered",
    "the poll after a failure did not render",
  );
  assert.equal(statusText.title, "recovered-db");
  assert.equal(statusDot.className, "status-dot ok");
});

function boardData(rows) {
  const counts = { backlog: 0, doing: 0, blocked: 0, done: 0 };
  for (const row of rows) counts[row.status] += 1;
  return { rows, counts };
}

function boardRow(id, task, status = "doing") {
  return { id, task, status, spec: "", updated: "", note: "" };
}

async function startBoard(t, rows) {
  const { elements, requests } = await startConsole(t, "#board");
  const view = elements.get("view");
  await waitFor(
    () => requests.some((request) => request.path === "/api/board?project=alpha"),
    "the initial board was not requested",
  );
  requestNamed(requests, "/api/board?project=alpha").resolve(boardData(rows));
  await waitFor(
    () => findAll(view, (node) => node.tagName === "ARTICLE").length === rows.length,
    "the initial board cards did not render",
  );
  return { view, requests };
}

function moveButton(card, target) {
  const button = findAll(card, (node) => node.tagName === "BUTTON").find(
    (candidate) => candidate.textContent === `Move to ${target}`,
  );
  assert.ok(button, `missing move button for ${target}`);
  return button;
}

test("F42: board moves for the same task are serialized", async (t) => {
  const { view, requests } = await startBoard(t, [boardRow("K1", "queued task")]);
  const card = view.querySelector("article");
  moveButton(card, "backlog").listeners.get("click")();
  moveButton(card, "blocked").listeners.get("click")();

  const movePath = "/api/board/tasks/K1/move?project=alpha";
  await waitFor(
    () => requests.some((request) => request.path === movePath),
    "the first move was not requested",
  );
  assert.equal(
    requests.filter((request) => request.path === movePath).length,
    1,
    "the second move started before the first move finished",
  );

  requestNamed(requests, movePath).resolve(boardRow("K1", "queued task", "backlog"));
  await waitFor(
    () => requests.filter((request) => request.path === "/api/board?project=alpha").length === 2,
    "the first move reload was not requested",
  );
  requests.filter((request) => request.path === "/api/board?project=alpha")[1].resolve(
    boardData([boardRow("K1", "queued task", "backlog")]),
  );
  await waitFor(
    () => requests.filter((request) => request.path === movePath).length === 2,
    "the queued move did not start after the first move completed",
  );
  requests.filter((request) => request.path === movePath)[1].resolve(
    boardRow("K1", "queued task", "blocked"),
  );
  await waitFor(
    () => requests.filter((request) => request.path === "/api/board?project=alpha").length === 3,
    "the queued move reload was not requested",
  );
  requests.filter((request) => request.path === "/api/board?project=alpha")[2].resolve(
    boardData([boardRow("K1", "queued task", "blocked")]),
  );
});

test("F42: stale board reload cannot replace newer board state", async (t) => {
  const { view, requests } = await startBoard(t, [
    boardRow("K1", "first task"),
    boardRow("K2", "second task"),
  ]);
  const cards = findAll(view, (node) => node.tagName === "ARTICLE");
  moveButton(cards[0], "backlog").listeners.get("click")();
  await waitFor(
    () => requests.some((request) => request.path === "/api/board/tasks/K1/move?project=alpha"),
    "the first task move was not requested",
  );
  requestNamed(requests, "/api/board/tasks/K1/move?project=alpha").resolve(
    boardRow("K1", "first task", "backlog"),
  );
  await waitFor(
    () => requests.filter((request) => request.path === "/api/board?project=alpha").length === 2,
    "the first move reload was not requested",
  );

  moveButton(cards[1], "blocked").listeners.get("click")();
  await waitFor(
    () => requests.some((request) => request.path === "/api/board/tasks/K2/move?project=alpha"),
    "the second task move was not requested",
  );
  requestNamed(requests, "/api/board/tasks/K2/move?project=alpha").resolve(
    boardRow("K2", "second task", "blocked"),
  );
  await waitFor(
    () => requests.filter((request) => request.path === "/api/board?project=alpha").length === 3,
    "the second move reload was not requested",
  );

  const reloads = requests.filter((request) => request.path === "/api/board?project=alpha");
  reloads[2].resolve(boardData([
    boardRow("K1", "newer board state", "backlog"),
    boardRow("K2", "newer board state", "blocked"),
  ]));
  await waitFor(
    () => view.textContent.includes("newer board state"),
    "the newer board state did not render",
  );
  reloads[1].resolve(boardData([
    boardRow("K1", "stale board state"),
    boardRow("K2", "stale board state"),
  ]));
  await new Promise((resolve) => setImmediate(resolve));
  assert.match(view.textContent, /newer board state/);
  assert.doesNotMatch(view.textContent, /stale board state/);
});

test("F43: worklog history and search include records beyond 200", async (t) => {
  const { elements, requests } = await startConsole(t, "#logs");
  const view = elements.get("view");
  const firstPagePath = "/api/worklogs?limit=200&offset=0&project=alpha";
  const secondPagePath = "/api/worklogs?limit=200&offset=200&project=alpha";
  await waitFor(
    () => requests.some((request) => request.path === firstPagePath),
    "the first worklog page was not requested",
  );
  requestNamed(requests, "/api/roles?project=alpha").resolve([
    { id: "dev", name: "Developer", icon: "D", title: "Engineer" },
  ]);
  requestNamed(requests, firstPagePath).resolve(
    Array.from({ length: 200 }, (_, index) => ({
      id: index + 1,
      role_id: "dev",
      date: "2026-10-31",
      summary: `first page log ${index + 1}`,
      files: [],
      commit_hash: null,
    })),
  );
  await waitFor(
    () => requests.some((request) => request.path === secondPagePath),
    "the second worklog page was not requested",
  );
  requestNamed(requests, secondPagePath).resolve([
    {
      id: 201,
      role_id: "dev",
      date: "2026-10-30",
      summary: "record beyond two hundred",
      files: [],
      commit_hash: null,
    },
  ]);
  await waitFor(
    () => view.textContent.includes("201 of 201 logs"),
    "the complete worklog history did not render",
  );
  assert.match(view.textContent, /record beyond two hundred/);

  const search = findAll(view, (node) => node.tagName === "INPUT").find(
    (input) => input.type === "search",
  );
  assert.ok(search, "the worklog search input did not render");
  search.value = "beyond two hundred";
  search.listeners.get("input")();
  assert.match(view.textContent, /1 of 201 logs/);
  assert.match(view.textContent, /record beyond two hundred/);
  assert.equal(
    requests.filter((request) => request.path === firstPagePath).length,
    1,
    "the first worklog page was requested repeatedly",
  );
  assert.equal(
    requests.filter((request) => request.path === secondPagePath).length,
    1,
    "the second worklog page was requested repeatedly",
  );
  assert.equal(
    requests.filter((request) => request.path.startsWith("/api/worklogs?")).length,
    2,
    "pagination did not stop at the short page",
  );
});
