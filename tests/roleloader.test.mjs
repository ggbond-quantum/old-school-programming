import test from "node:test";
import assert from "node:assert/strict";
import { mkdtempSync, readFileSync, existsSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { spawnSync } from "node:child_process";

import { packageFiles, renderPrompt, validateRoleId } from "../scripts/roleloader.mjs";

const HERE = dirname(fileURLToPath(import.meta.url));
const CLI = join(HERE, "..", "scripts", "roleloader.mjs");

function runCli(args, env = {}) {
  return spawnSync(process.execPath, [CLI, ...args], {
    cwd: join(HERE, ".."),
    env: { ...process.env, ...env },
    encoding: "utf8",
  });
}

test("validateRoleId accepts a slug and rejects bad ids", () => {
  assert.equal(validateRoleId("architect"), null);
  assert.equal(validateRoleId("test-role-2"), null);
  assert.notEqual(validateRoleId("Bad_ID"), null);
  assert.notEqual(validateRoleId(""), null);
  assert.notEqual(validateRoleId("-leading"), null);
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
