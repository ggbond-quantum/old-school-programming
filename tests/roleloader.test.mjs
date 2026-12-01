import test from "node:test";
import assert from "node:assert/strict";
import { mkdtempSync, mkdirSync, readFileSync, existsSync, rmSync, writeFileSync } from "node:fs";
import { EventEmitter } from "node:events";
import { tmpdir } from "node:os";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { spawn, spawnSync } from "node:child_process";

import {
  discoverOspRuntime,
  packageFiles,
  parseId,
  renderPrompt,
  resolveProjectRef,
  rewriteRoleId,
  rewriteSkillReferences,
  runtimePort,
  splitList,
  startServer,
  stop,
  validateRoleId,
  withProject,
  writePidFile,
} from "../scripts/roleloader.mjs";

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

test("parseId accepts only complete positive safe-integer IDs", () => {
  assert.equal(parseId("7"), 7);
  assert.equal(parseId(12), 12);
  assert.equal(parseId("9007199254740991"), Number.MAX_SAFE_INTEGER);
  for (const value of [
    "12x", "1.5", "1e3", "+7", " 7", "7 ", "007", "", "0", "-2",
    "9007199254740992", Number.MAX_SAFE_INTEGER + 1, 1.5, Infinity, NaN,
    null, undefined, true, [], {},
  ]) {
    assert.equal(parseId(value), null, String(value));
  }
});

test("rewriteRoleId replaces only the [role] id", () => {
  const text = '[role]\nid = "architect"\nname = "Winston"\n';

  assert.equal(
    rewriteRoleId(text, "win"),
    '[role]\nid = "win"\nname = "Winston"\n'
  );
});

test("rewriteSkillReferences rewrites the package path and load command", () => {
  const text =
    "Lives in `roles/architect/`; load with `node scripts/roleloader.mjs load architect --json`.";

  assert.equal(
    rewriteSkillReferences(text, "architect", "win"),
    "Lives in `roles/win/`; load with `node scripts/roleloader.mjs load win --json`."
  );
});

test("help lists rename-role and the osp role-rename mapping", () => {
  const result = runCli(["--help"]);

  assert.equal(result.status, 0);
  assert.match(result.stdout, /\brename-role\b/);
  const cli = readFileSync(join(HERE, "..", "cli", "osp.py"), "utf8");
  assert.match(cli, /"role-rename":\s*"rename-role"/);
  assert.match(cli, /osp role-rename <old> <new>/);
});

test("rename-role refuses missing arguments, invalid ids, and the same id", () => {
  const missing = runCli(["rename-role"]);
  assert.equal(missing.status, 1);
  assert.match(missing.stderr, /usage: roleloader rename-role/);

  const invalid = runCli(["rename-role", "Bad_ID", "win"]);
  assert.equal(invalid.status, 1);
  assert.match(invalid.stderr, /lowercase/);

  const same = runCli(["rename-role", "architect", "architect"]);
  assert.equal(same.status, 1);
  assert.match(same.stderr, /same/);
});

test("rename-role refuses a missing package before calling the server", () => {
  const root = mkdtempSync(join(tmpdir(), "osp-rename-"));
  mkdirSync(join(root, "roles"), { recursive: true });

  const result = runCli(
    ["rename-role", "ghost", "win", "--project", root],
    { OSP_ROLE_PORT: "1" }
  );

  assert.equal(result.status, 1);
  assert.match(result.stderr, /role package not found/);
});

test("rename-role refuses an existing target package or ledger", () => {
  const root = mkdtempSync(join(tmpdir(), "osp-rename-target-"));
  mkdirSync(join(root, "roles", "old-role"), { recursive: true });
  mkdirSync(join(root, "roles", "new-role"), { recursive: true });

  const packageResult = runCli(
    ["rename-role", "old-role", "new-role", "--project", root],
    { OSP_ROLE_PORT: "1" }
  );
  assert.equal(packageResult.status, 1);
  assert.match(packageResult.stderr, /role package already exists/);

  rmSync(join(root, "roles", "new-role"), { recursive: true });
  mkdirSync(join(root, ".osp", "roles", "new-role"), { recursive: true });
  const ledgerResult = runCli(
    ["rename-role", "old-role", "new-role", "--project", root],
    { OSP_ROLE_PORT: "1" }
  );
  assert.equal(ledgerResult.status, 1);
  assert.match(ledgerResult.stderr, /ledger already exists/);
});

test("help lists the gate and log verbs", () => {
  const result = runCli(["--help"]);

  assert.equal(result.status, 0);
  for (const verb of ["request", "requests", "approve", "reject", "log"]) {
    assert.match(result.stdout, new RegExp(verb));
  }
});

test("run-start and run-close are no longer commands", () => {
  for (const verb of ["run-start", "run-close"]) {
    const result = runCli([verb]);
    assert.equal(result.status, 1, verb);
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
  const root = mkdtempSync(join(tmpdir(), "osp-board-"));
  mkdirSync(join(root, ".osp"), { recursive: true });
  mkdirSync(join(root, "docs", "specs"), { recursive: true });
  writeFileSync(join(root, "docs", "specs", "gated.md"), "- [x] done\n- [ ] still open\n");
  writeFileSync(
    join(root, ".osp", "kanban.md"),
    [
      "# Kanban — cross-session task pool",
      "",
      "| id | task | status | spec | updated | note |",
      "|---|---|---|---|---|---|",
      "| K1 | gated task | doing | docs/specs/gated.md | 2026-10-28T10:00:00 | |",
      "",
    ].join("\n"),
  );

  const result = await runCliAsync(["board-move", "K1", "done", "--project", root], {
    OSP_ROLE_PORT: "1",
  });

  assert.equal(result.status, 1);
  assert.match(result.stdout, /REFUSED/);
});

test("board-add and board --json work on the local file with no server", () => {
  const root = mkdtempSync(join(tmpdir(), "osp-board-local-"));
  mkdirSync(join(root, ".osp"), { recursive: true });
  const env = { OSP_ROLE_PORT: "1" };

  const add = runCli(["board-add", "ship it", "--project", root], env);
  assert.equal(add.status, 0, add.stderr);
  assert.match(add.stdout, /added K1/);

  const list = runCli(["board", "--json", "--project", root], env);
  assert.equal(list.status, 0, list.stderr);
  const payload = JSON.parse(list.stdout);
  assert.equal(payload.rows[0].task, "ship it");
  assert.equal(payload.counts.backlog, 1);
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

test("help mentions the --project selector", () => {
  const result = runCli(["--help"]);

  assert.equal(result.status, 0);
  assert.match(result.stdout, /--project/);
});

test("help lists the serve --foreground flag", () => {
  const result = runCli(["--help"]);

  assert.equal(result.status, 0);
  assert.match(result.stdout, /--foreground/);
});

test("serve --foreground exits 1 fast with install guidance when no runtime exists", () => {
  const cwd = mkdtempSync(join(tmpdir(), "osp-no-runtime-"));
  const empty = mkdtempSync(join(tmpdir(), "osp-empty-path-"));
  const env = { ...process.env };
  for (const key of Object.keys(env)) {
    if (/^path$/i.test(key) || /^OSP_(RUNTIME_DIR|ROLE_PORT|PROJECT|PYTHON|ROLES_DIR)$/.test(key)) {
      delete env[key];
    }
  }
  env.PATH = empty;
  env.OSP_ROLE_PORT = "1";

  const result = spawnSync(process.execPath, [CLI, "serve", "--foreground"], {
    cwd,
    env,
    encoding: "utf8",
    timeout: 5000,
  });

  assert.equal(result.error, undefined, "foreground serve must not hang");
  assert.equal(result.status, 1);
  assert.match(result.stderr, /no OSP runtime/i);
  assert.match(result.stderr, /osp install/i);
  assert.match(result.stderr, /osp serve --data/i);
  assert.ok(!existsSync(join(cwd, ".osp", "role-server.pid")));
});

test("withProject encodes the project id and keeps other query params", () => {
  assert.equal(withProject("/api/roles", null), "/api/roles");
  assert.equal(withProject("/api/roles", undefined), "/api/roles");
  assert.equal(withProject("/api/roles", "alpha"), "/api/roles?project=alpha");
  assert.equal(
    withProject("/api/commits/requests?limit=2", "alpha beta"),
    "/api/commits/requests?limit=2&project=alpha%20beta"
  );
});

test("runtimePort prefers runtime.json, then OSP_ROLE_PORT, then 6677", () => {
  assert.equal(runtimePort({ port: 7001 }, {}), "7001");
  assert.equal(runtimePort({ port: "7003" }, {}), "7003");
  assert.equal(runtimePort({}, { OSP_ROLE_PORT: "7002" }), "7002");
  assert.equal(runtimePort(null, {}), "6677");
  assert.equal(runtimePort(undefined, {}), "6677");
});

test("resolveProjectRef reads an explicit directory config", () => {
  const root = mkdtempSync(join(tmpdir(), "osp-project-"));
  mkdirSync(join(root, ".osp"), { recursive: true });
  writeFileSync(
    join(root, ".osp", "config.json"),
    JSON.stringify({ project_id: "alpha", runtime_dir: join(root, "runtime") })
  );

  const ref = resolveProjectRef(root, { cwd: tmpdir(), env: {} });

  assert.equal(ref.id, "alpha");
  assert.equal(ref.root, root);
  assert.equal(ref.runtimeDir, join(root, "runtime"));
});

test("resolveProjectRef treats a bare value as a project id", () => {
  const cwd = mkdtempSync(join(tmpdir(), "osp-cwd-"));

  const ref = resolveProjectRef("delta", { cwd, env: {} });

  assert.deepEqual(ref, { id: "delta", root: null, runtimeDir: null });
});

test("resolveProjectRef falls back to OSP_PROJECT then a local config", () => {
  const empty = mkdtempSync(join(tmpdir(), "osp-empty-"));

  assert.equal(resolveProjectRef(undefined, { cwd: empty, env: {} }), null);
  assert.deepEqual(
    resolveProjectRef(undefined, { cwd: empty, env: { OSP_PROJECT: "beta" } }),
    { id: "beta", root: null, runtimeDir: null }
  );

  const root = mkdtempSync(join(tmpdir(), "osp-project-"));
  mkdirSync(join(root, ".osp"), { recursive: true });
  writeFileSync(
    join(root, ".osp", "config.json"),
    JSON.stringify({ project_id: "gamma", runtime_dir: root })
  );

  const local = resolveProjectRef(undefined, { cwd: root, env: {} });

  assert.equal(local.id, "gamma");
  assert.equal(local.root, root);
  assert.equal(local.runtimeDir, root);
});

function fakeRuntime(prefix = "osp-runtime-") {
  const root = mkdtempSync(join(tmpdir(), prefix));
  mkdirSync(join(root, "server"), { recursive: true });
  writeFileSync(join(root, "server", "__main__.py"), "# fake server entry\n");
  mkdirSync(join(root, ".venv", "Scripts"), { recursive: true });
  writeFileSync(join(root, ".venv", "Scripts", "python.exe"), "");
  mkdirSync(join(root, "cli"), { recursive: true });
  writeFileSync(join(root, "cli", "osp.py"), "# fake cli\n");
  mkdirSync(join(root, "bin"), { recursive: true });
  writeFileSync(
    join(root, "bin", "osp.cmd"),
    `@echo off\r\n"${join(root, "cli", "osp.py")}" %*\r\n`
  );
  writeFileSync(join(root, "runtime.json"), JSON.stringify({ port: 7123 }));
  return root;
}

test("discoverOspRuntime reads a PATH shim that points at cli/osp.py", () => {
  const root = fakeRuntime();

  assert.equal(discoverOspRuntime({ PATH: join(root, "bin") }), root);
});

test("discoverOspRuntime skips a shim whose install has no server", () => {
  const root = fakeRuntime("osp-no-server-");
  rmSync(join(root, "server"), { recursive: true });
  const empty = mkdtempSync(join(tmpdir(), "osp-empty-path-"));

  assert.equal(discoverOspRuntime({ PATH: join(root, "bin") }), null);
  assert.equal(discoverOspRuntime({ PATH: empty }), null);
});

test("serve exits 1 fast with install guidance when no runtime exists", () => {
  const cwd = mkdtempSync(join(tmpdir(), "osp-no-runtime-"));
  const empty = mkdtempSync(join(tmpdir(), "osp-empty-path-"));
  const env = { ...process.env };
  for (const key of Object.keys(env)) {
    if (/^path$/i.test(key) || /^OSP_(RUNTIME_DIR|ROLE_PORT|PROJECT|PYTHON|ROLES_DIR)$/.test(key)) {
      delete env[key];
    }
  }
  env.PATH = empty;
  env.OSP_ROLE_PORT = "1";

  const result = spawnSync(process.execPath, [CLI, "serve"], {
    cwd,
    env,
    encoding: "utf8",
    timeout: 5000,
  });

  assert.equal(result.error, undefined, "serve must not hang until the spawn timeout");
  assert.equal(result.status, 1);
  assert.match(result.stderr, /no OSP runtime/i);
  assert.match(result.stderr, /osp install/i);
  assert.match(result.stderr, /osp serve --data/i);
  assert.ok(!existsSync(join(cwd, ".osp", "role-server.pid")));
});

test("writePidFile writes the pid or returns false without throwing", () => {
  const dir = mkdtempSync(join(tmpdir(), "osp-pid-"));
  const path = join(dir, "role-server.pid");

  assert.equal(writePidFile(path, 4321), true);
  assert.equal(readFileSync(path, "utf8").trim(), "4321");

  const blocked = join(dir, "blocked");
  mkdirSync(blocked);
  assert.equal(writePidFile(blocked, 99), false);
});

function fakeChild(pid = 424242) {
  const child = new EventEmitter();
  child.pid = pid;
  child.exitCode = null;
  child.signalCode = null;
  child.killCalls = 0;
  child.unref = () => {};
  return child;
}

function startupPaths() {
  const dir = mkdtempSync(join(tmpdir(), "osp-startup-failure-"));
  return {
    pid: join(dir, "role-server.pid"),
    log: join(dir, "role-server.log"),
  };
}

test("failed startup terminates and reaps fake children before removing their PIDs", async () => {
  for (const foreground of [false, true]) {
    const child = fakeChild();
    child.kill = () => {
      child.killCalls += 1;
      setImmediate(() => {
        child.exitCode = 0;
        child.emit("exit", 0, null);
      });
      return true;
    };
    const paths = startupPaths();

    await assert.rejects(
      startServer("fake-python", tmpdir(), {}, paths.pid, paths.log, foreground, {
        spawnProcess: () => child,
        checkHealth: async () => null,
        reapTimeoutMs: 20,
      }),
      /did not become healthy/,
    );

    assert.equal(child.killCalls, 1, `foreground=${foreground}`);
    assert.equal(child.exitCode, 0, `foreground=${foreground}`);
    assert.equal(existsSync(paths.pid), false, `foreground=${foreground}`);
  }
});

test("failed startup retains a live fake child PID with an explicit error", async () => {
  const child = fakeChild();
  child.kill = () => {
    child.killCalls += 1;
    return false;
  };
  const paths = startupPaths();

  await assert.rejects(
    startServer("fake-python", tmpdir(), {}, paths.pid, paths.log, false, {
      spawnProcess: () => child,
      checkHealth: async () => null,
      reapTimeoutMs: 20,
    }),
    /live child PID 424242.*pid file retained/,
  );

  assert.equal(child.killCalls, 1);
  assert.equal(child.exitCode, null);
  assert.equal(readFileSync(paths.pid, "utf8").trim(), "424242");
});

test("failed stop retains the PID file for retry and reports failure", async (context) => {
  const root = mkdtempSync(join(tmpdir(), "osp-stop-failure-"));
  const pidPath = join(root, ".osp", "role-server.pid");
  mkdirSync(dirname(pidPath), { recursive: true });
  writeFileSync(pidPath, "434343\n");
  const signals = [];
  context.mock.method(console, "log", () => {});
  const previousExitCode = process.exitCode;
  context.after(() => {
    process.exitCode = previousExitCode;
  });

  await stop({ runtimeDir: root }, {
    requestJson: async () => { throw new Error("unavailable"); },
    killProcess: (pid) => { signals.push(pid); },
    waitUntilDown: async () => false,
  });

  assert.deepEqual(signals, [434343]);
  assert.equal(process.exitCode, 1);
  assert.equal(readFileSync(pidPath, "utf8"), "434343\n");
});

test("confirmed stop removes the PID file", async (context) => {
  const root = mkdtempSync(join(tmpdir(), "osp-stop-success-"));
  const pidPath = join(root, ".osp", "role-server.pid");
  mkdirSync(dirname(pidPath), { recursive: true });
  writeFileSync(pidPath, "434343\n");
  context.mock.method(console, "log", () => {});

  await stop({ runtimeDir: root }, {
    requestJson: async () => ({}),
    killProcess: () => { throw new Error("must not signal after accepted shutdown"); },
    waitUntilDown: async () => true,
  });

  assert.equal(existsSync(pidPath), false);
});

test("new --project <directory> writes into that project's roles", () => {
  const root = mkdtempSync(join(tmpdir(), "osp-project-"));
  mkdirSync(join(root, ".osp"), { recursive: true });
  writeFileSync(
    join(root, ".osp", "config.json"),
    JSON.stringify({ project_id: "epsilon", runtime_dir: join(root, "runtime") })
  );

  const result = runCli(["new", "test-role", "--project", root]);

  assert.equal(result.status, 0, result.stderr);
  assert.ok(existsSync(join(root, "roles", "test-role", "role.toml")));
});
