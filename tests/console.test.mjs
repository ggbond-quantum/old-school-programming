import test from "node:test";
import assert from "node:assert/strict";

import {
  buildConstellation,
  positionNodes,
  seedUnit,
  simulate,
} from "../console/dist/graph.js";
import { buildModuleLayout } from "../console/dist/module-layout.js";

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
