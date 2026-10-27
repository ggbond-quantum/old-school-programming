import test from "node:test";
import assert from "node:assert/strict";
import { mkdtempSync, readFileSync, existsSync } from "node:fs";
import { createServer } from "node:http";
import { tmpdir } from "node:os";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { spawn, spawnSync } from "node:child_process";

import { packageFiles, parseId, renderPrompt, splitList, validateRoleId } from "../scripts/roleloader.mjs";

const HERE = dirname(fileURLToPath(import.meta.url));
const CLI = join(HERE, "..", "scripts", "roleloader.mjs");

function runCli(args, env = {}) {
  return spawnSync(process.execPath, [CLI, ...args], {
    cwd: join(HERE, ".."),
    env: { ...process.env, ...env },
    encoding: "utf8",
  });
}

function runCliAsync(args, env = {}) {
  return new Promise((done) => {
    const child = spawn(process.execPath, [CLI, ...args], {
      cwd: join(HERE, ".."),
      env: { ...process.env, ...env },
    });
    let stdout = "";
    let stderr = "";
    child.stdout.setEncoding("utf8");
    child.stderr.setEncoding("utf8");
    child.stdout.on("data", (chunk) => {
      stdout += chunk;
    });
    child.stderr.on("data", (chunk) => {
      stderr += chunk;
    });
    child.on("close", (status) => done({ status, stdout, stderr }));
  });
}

test("validateRoleId accepts a slug and rejects bad ids", () => {
  assert.equal(validateRoleId("architect"), null);
  assert.equal(validateRoleId("test-role-2"), null);
  assert.notEqual(validateRoleId("Bad_ID"), null);
  assert.notEqual(validateRoleId(""), null);
  assert.notEqual(validateRoleId("-leading"), null);
});

test("splitList trims comma-separated values and drops blanks", () => {
  assert.deepEqual(splitList("dev, engineer ,,"), ["dev", "engineer"]);
  assert.deepEqual(splitList("README.md"), ["README.md"]);
  assert.deepEqual(splitList(undefined), []);
  assert.deepEqual(splitList(42), []);
});

test("parseId accepts positive integers only", () => {
  assert.equal(parseId("7"), 7);
  assert.equal(parseId(12), 12);
  assert.equal(parseId("0"), null);
  assert.equal(parseId("-2"), null);
  assert.equal(parseId("abc"), null);
  assert.equal(parseId(undefined), null);
});

test("help lists the orchestration verbs", () => {
  const result = runCli(["--help"]);

  assert.equal(result.status, 0);
  for (const verb of ["run-start", "run-close", "request", "requests", "approve", "reject", "log"]) {
    assert.match(result.stdout, new RegExp(verb));
  }
});

test("help lists the board verbs", () => {
  const result = runCli(["--help"]);

  assert.equal(result.status, 0);
  for (const verb of ["board", "board-add", "board-move"]) {
    assert.match(result.stdout, new RegExp(`\\b${verb}\\b`));
  }
});

test("board-move surfaces a refused move and exits 1", async () => {
  const server = createServer((request, response) => {
    response.writeHead(409, { "content-type": "application/json" });
    response.end(
      JSON.stringify({ detail: "REFUSED: spec still has 1 unchecked criterion" })
    );
  });
  await new Promise((done) => server.listen(0, "127.0.0.1", done));
  try {
    const port = String(server.address().port);
    const result = await runCliAsync(["board-move", "K1", "done"], {
      OSP_ROLE_PORT: port,
    });

    assert.equal(result.status, 1);
    assert.match(result.stderr, /REFUSED/);
  } finally {
    await new Promise((done) => server.close(done));
  }
});

test("packageFiles writes the required fields and no menu action", () => {
  const files = packageFiles({
    id: "test-role",
    name: "Test",
    title: "Test Role",
    icon: "T",
  });

  assert.match(files.toml, /^\[role\]/);
  assert.match(files.toml, /id = "test-role"/);
  assert.match(files.toml, /name = "Test"/);
  assert.match(files.toml, /\[activation\]/);
  assert.match(files.skill, /# Test — Test Role/);
});

test("renderPrompt includes every activation section", () => {
  const prompt = renderPrompt({
    profile: {
      id: "architect",
      name: "Winston",
      title: "System Architect",
      icon: "🏗️",
      role: "Convert requirements into architecture.",
      identity: "Pragmatic.",
      communication_style: "Calm.",
      principles: ["Rule of Three."],
    },
    skill_md: "# Winston\n",
    worklogs: [{ date: "2026-10-27", summary: "Did a thing" }],
    adrs: [{ name: "2026-10-27-x.md", title: "X", path: "docs/adr/2026-10-27-x.md" }],
    context_excerpt: "context",
  });

  assert.match(prompt, /Winston/);
  assert.match(prompt, /Did a thing/);
  assert.match(prompt, /2026-10-27-x\.md/);
  assert.match(prompt, /context/);
  assert.match(prompt, /Rule of Three/);
});

test("new writes a package into the roles directory", () => {
  const roles = mkdtempSync(join(tmpdir(), "osp-roles-"));
  const result = runCli(
    ["new", "test-role", "--name", "Test", "--title", "Test Role"],
    { OSP_ROLES_DIR: roles }
  );

  assert.equal(result.status, 0, result.stderr);
  assert.ok(existsSync(join(roles, "test-role", "role.toml")));
  assert.ok(existsSync(join(roles, "test-role", "SKILL.md")));
  assert.match(
    readFileSync(join(roles, "test-role", "role.toml"), "utf8"),
    /id = "test-role"/
  );
});

test("new refuses an existing role id", () => {
  const roles = mkdtempSync(join(tmpdir(), "osp-roles-"));
  const env = { OSP_ROLES_DIR: roles };
  assert.equal(runCli(["new", "test-role"], env).status, 0);

  const again = runCli(["new", "test-role"], env);

  assert.equal(again.status, 1);
  assert.match(again.stderr, /already exists/);
});

test("new refuses an invalid role id", () => {
  const roles = mkdtempSync(join(tmpdir(), "osp-roles-"));
  const result = runCli(["new", "Bad_ID"], { OSP_ROLES_DIR: roles });

  assert.equal(result.status, 1);
  assert.match(result.stderr, /lowercase/);
});
