#!/usr/bin/env node
/**
 * roleloader — list, sync, load, create, and manage the local role server.
 *
 * Built-in Node modules only. All server calls go to 127.0.0.1.
 */
import { closeSync, cpSync, existsSync, mkdirSync, openSync, readFileSync, renameSync, rmSync, statSync, unlinkSync, writeFileSync } from "node:fs";
import { execFileSync, spawn } from "node:child_process";
import { request as httpRequest } from "node:http";
import { delimiter, dirname, join, relative, resolve } from "node:path";
import { pathToFileURL } from "node:url";

const DEFAULT_PORT = "6677";
const ICON_DEFAULT = "🤖";
const RUNTIME_FILE = "runtime.json";

export function apiBase(port = process.env.OSP_ROLE_PORT || DEFAULT_PORT) {
  return `http://127.0.0.1:${port}`;
}

export function withProject(path, projectId) {
  if (!projectId) {
    return path;
  }
  const separator = path.includes("?") ? "&" : "?";
  return `${path}${separator}project=${encodeURIComponent(String(projectId))}`;
}

export function runtimePort(runtime, env = process.env) {
  if (runtime && runtime.port !== undefined && runtime.port !== null && runtime.port !== "") {
    return String(runtime.port);
  }
  return env.OSP_ROLE_PORT || DEFAULT_PORT;
}

function readProjectConfig(root) {
  const path = resolve(root, ".osp", "config.json");
  if (!existsSync(path)) {
    return null;
  }
  try {
    return JSON.parse(readFileSync(path, "utf8"));
  } catch {
    return null;
  }
}

function readRuntimeJson(runtime) {
  const path = join(runtime, RUNTIME_FILE);
  if (!existsSync(path)) {
    return {};
  }
  try {
    return JSON.parse(readFileSync(path, "utf8"));
  } catch {
    return {};
  }
}

const SERVER_ENTRY = join("server", "__main__.py");

/** The runtime's venv interpreter, or null when it is not a real runtime. */
export function venvPython(root) {
  const candidates = [
    join(root, ".venv", "Scripts", "python.exe"),
    join(root, ".venv", "bin", "python"),
  ];
  for (const candidate of candidates) {
    if (existsSync(candidate)) {
      return candidate;
    }
  }
  return null;
}

/** A runtime directory is usable only with the server entry and a venv python. */
export function hasRuntime(root) {
  return Boolean(root) && existsSync(join(root, SERVER_ENTRY)) && Boolean(venvPython(root));
}

function shimRuntimeRoot(shimPath, dir) {
  let text = "";
  try {
    text = readFileSync(shimPath, "utf8");
  } catch {
    return null;
  }
  const match = text.match(/["']([^"']+?cli[\\/]osp\.py)["']/i);
  if (match) {
    return resolve(dirname(match[1]), "..");
  }
  return resolve(dir, "..");
}

/**
 * Find an installed OSP runtime through the `osp` shim on PATH.
 * Returns the install root, or null when PATH has no usable runtime.
 */
export function discoverOspRuntime(env = process.env) {
  const search = env.PATH || env.Path || "";
  for (const entry of search.split(delimiter)) {
    const dir = entry.trim().replace(/^"+|"+$/g, "");
    if (!dir) {
      continue;
    }
    for (const name of ["osp.cmd", "osp.bat", "osp"]) {
      const shim = join(dir, name);
      if (!existsSync(shim)) {
        continue;
      }
      const root = shimRuntimeRoot(shim, dir);
      if (hasRuntime(root)) {
        return root;
      }
    }
  }
  return null;
}

/**
 * Resolve a --project reference.
 * Order: the flag (id or directory), OSP_PROJECT, ./.osp/config.json, dev mode.
 */
export function resolveProjectRef(ref, options = {}) {
  const cwd = options.cwd || process.cwd();
  const env = options.env || process.env;
  const value = typeof ref === "string" && ref.trim() ? ref.trim() : null;

  if (value) {
    const candidate = resolve(cwd, value);
    if (existsSync(candidate) && statSync(candidate).isDirectory()) {
      const config = readProjectConfig(candidate) || {};
      return {
        id: config.project_id || null,
        root: candidate,
        runtimeDir: config.runtime_dir || null,
      };
    }
    return { id: value, root: null, runtimeDir: null };
  }

  if (env.OSP_PROJECT) {
    return { id: String(env.OSP_PROJECT), root: null, runtimeDir: null };
  }

  const config = readProjectConfig(cwd);
  if (config && config.project_id) {
    return {
      id: config.project_id,
      root: cwd,
      runtimeDir: config.runtime_dir || null,
    };
  }

  return null;
}

/** Build the CLI context: project id/root, runtime directory, and port. */
function buildContext(ref, env = process.env) {
  let runtimeDir = null;
  if (ref && ref.runtimeDir) {
    runtimeDir = resolve(ref.runtimeDir);
  } else if (env.OSP_RUNTIME_DIR) {
    runtimeDir = resolve(env.OSP_RUNTIME_DIR);
  }
  const runtime = runtimeDir ? readRuntimeJson(runtimeDir) : null;
  return {
    projectId: (ref && ref.id) || null,
    projectRoot: (ref && ref.root) || null,
    runtimeDir,
    port: runtimePort(runtime, env),
  };
}

export function validateRoleId(id) {
  if (/^[a-z0-9][a-z0-9-]*$/.test(id)) {
    return null;
  }
  return "role id must use lowercase letters, digits, and hyphens (no leading hyphen)";
}

export function splitList(value) {
  if (typeof value !== "string") {
    return [];
  }
  return value
    .split(",")
    .map((part) => part.trim())
    .filter(Boolean);
}

export function parseId(value) {
  if (
    (typeof value !== "string" && typeof value !== "number")
    || !/^[1-9][0-9]*$/.test(String(value))
  ) {
    return null;
  }
  const parsed = Number(value);
  return Number.isSafeInteger(parsed) ? parsed : null;
}

export function rewriteRoleId(text, newId) {
  return text.replace(/^id\s*=\s*"[^"]*"/m, `id = "${newId}"`);
}

export function rewriteSkillReferences(text, oldId, newId) {
  return text
    .split(`roles/${oldId}/`)
    .join(`roles/${newId}/`)
    .split(`load ${oldId}`)
    .join(`load ${newId}`);
}

function tomlString(value) {
  return JSON.stringify(String(value));
}

export function packageFiles({ id, name, title, icon = ICON_DEFAULT }) {
  const toml = `[role]
id = ${tomlString(id)}
name = ${tomlString(name)}
title = ${tomlString(title)}
icon = ${tomlString(icon)}
role = "Describe what this role does."
identity = "Describe the stance this role takes."
communication_style = "Describe how this role talks."
principles = []

[activation]
prepend = []
append = []
persistent_facts = []
`;

  const skill = `# ${name} — ${title}

## Overview

You are ${name}, the ${title}. Describe the outcome this role owns and the
boundary it defends.

## Conventions

- This package lives in \`roles/${id}/\`; shared skills live in \`skills/osp-*/\`.
- \`{project-root}\`-prefixed paths resolve from the repository root.
- The profile, menu, and recent work logs come from the role server:
  \`node scripts/roleloader.mjs load ${id} --json\`.

## On Activation

1. Load the bundle and treat the profile and latest work logs as starting context.
2. Execute every \`[activation].prepend\` entry in order.
3. Adopt the persona from \`role.toml\`.
4. Load every \`[activation].persistent_facts\` entry.
5. Greet with the role icon, then continue.
6. Render the menu, or dispatch the item that clearly matches the request.
7. Execute every \`[activation].append\` entry in order.

## Menu Behavior

- \`skill\` items invoke the named skill by name.
- \`prompt\` items execute the prompt text directly.
`;

  return { toml, skill };
}

export function renderPrompt(bundle) {
  const profile = bundle.profile;
  const lines = [`# Role: ${profile.name} — ${profile.title} ${profile.icon}`, ""];
  lines.push("## Who you are");
  lines.push(`- Role: ${profile.role}`);
  lines.push(`- Identity: ${profile.identity}`);
  lines.push(`- Communication style: ${profile.communication_style}`);
  if (profile.principles?.length) {
    lines.push("- Principles:");
    for (const principle of profile.principles) {
      lines.push(`  - ${principle}`);
    }
  }

  lines.push("", "## Menu");
  if (profile.menu?.length) {
    for (const item of profile.menu) {
      const action = item.skill
        ? `skill:${item.skill}`
        : item.capability
          ? `capability:${item.capability}`
          : "prompt";
      lines.push(`- [${item.code}] ${item.description} (${action})`);
    }
  } else {
    lines.push("- (no menu items)");
  }

  lines.push("", "## Recent work logs");
  if (bundle.worklogs?.length) {
    for (const log of bundle.worklogs) {
      lines.push(`- ${log.date}: ${log.summary}`);
    }
  } else {
    lines.push("- (no work logs yet)");
  }

  lines.push("", "## Recent ADRs");
  if (bundle.adrs?.length) {
    for (const adr of bundle.adrs) {
      lines.push(`- ${adr.path} — ${adr.title}`);
    }
  } else {
    lines.push("- (no ADRs found)");
  }

  lines.push("", "## Project context excerpt", bundle.context_excerpt || "(no context)");
  lines.push("", "## Role procedure", bundle.skill_md || "(SKILL.md missing)");
  return lines.join("\n");
}

let activeContext = {
  projectId: null,
  projectRoot: null,
  runtimeDir: null,
  port: process.env.OSP_ROLE_PORT || DEFAULT_PORT,
};

function applyProjectOptions(options) {
  const ref = resolveProjectRef(
    typeof options.project === "string" ? options.project : undefined
  );
  activeContext = buildContext(ref);
  return activeContext;
}

function requestJson(path, options = {}) {
  const target = withProject(path, activeContext.projectId);
  const url = new URL(apiBase(activeContext.port) + target);
  const method = options.method || "GET";
  const payload = options.body ? JSON.stringify(options.body) : null;
  const headers = payload
    ? {
        "content-type": "application/json",
        "content-length": Buffer.byteLength(payload),
      }
    : {};

  return new Promise((resolvePromise, rejectPromise) => {
    const request = httpRequest(
      {
        hostname: url.hostname,
        port: url.port,
        path: `${url.pathname}${url.search}`,
        method,
        headers,
      },
      (response) => {
        let data = "";
        response.setEncoding("utf8");
        response.on("data", (chunk) => {
          data += chunk;
        });
        response.on("end", () => {
          let body = data;
          try {
            body = JSON.parse(data);
          } catch {
            // keep the raw text
          }
          if (response.statusCode >= 400) {
            const detail = typeof body === "string" ? body : JSON.stringify(body);
            rejectPromise(new Error(`HTTP ${response.statusCode}: ${detail}`));
          } else {
            resolvePromise(body);
          }
        });
      }
    );

    request.setTimeout(5000, () => request.destroy());
    request.on("error", () => {
      rejectPromise(
        new Error(
          `cannot reach the role server at ${apiBase(activeContext.port)}; start it with 'node scripts/roleloader.mjs serve'`
        )
      );
    });
    if (payload) {
      request.write(payload);
    }
    request.end();
  });
}

async function rolesDir(context) {
  if (process.env.OSP_ROLES_DIR) {
    return process.env.OSP_ROLES_DIR;
  }
  if (context.projectRoot) {
    return join(context.projectRoot, "roles");
  }
  if (context.projectId) {
    const projects = await requestJson("/api/projects");
    const entry = projects.find((item) => item.id === context.projectId);
    if (entry) {
      return join(entry.root, "roles");
    }
  }
  return resolve(process.cwd(), "roles");
}

function pidFile() {
  return resolve(process.cwd(), ".osp", "role-server.pid");
}

function logFile() {
  return resolve(process.cwd(), ".osp", "role-server.log");
}

function machinePidFile(runtimeDir) {
  return join(runtimeDir, ".osp", "role-server.pid");
}

function machineLogFile(runtimeDir) {
  return join(runtimeDir, ".osp", "role-server.log");
}

function pythonPath() {
  if (process.env.OSP_PYTHON) {
    return process.env.OSP_PYTHON;
  }
  const candidates = [
    resolve(process.cwd(), ".venv", "Scripts", "python.exe"),
    resolve(process.cwd(), ".venv", "bin", "python"),
  ];
  for (const candidate of candidates) {
    if (existsSync(candidate)) {
      return candidate;
    }
  }
  return "python";
}

function machinePython(runtimeDir) {
  const candidates = [
    join(runtimeDir, ".venv", "Scripts", "python.exe"),
    join(runtimeDir, ".venv", "bin", "python"),
  ];
  for (const candidate of candidates) {
    if (existsSync(candidate)) {
      return candidate;
    }
  }
  const runtime = readRuntimeJson(runtimeDir);
  if (typeof runtime.python === "string" && runtime.python.trim()) {
    return runtime.python;
  }
  return process.env.OSP_PYTHON || "python";
}

function sleep(milliseconds) {
  return new Promise((done) => setTimeout(done, milliseconds));
}

async function waitForHealth(timeoutMs, shouldStop = null) {
  const deadline = Date.now() + timeoutMs;
  while (Date.now() < deadline) {
    if (shouldStop && shouldStop()) {
      return null;
    }
    try {
      const health = await requestJson("/api/health");
      if (health.status === "ok") {
        return health;
      }
    } catch {
      // not up yet
    }
    await sleep(300);
  }
  return null;
}

async function waitUntilDown(timeoutMs) {
  const deadline = Date.now() + timeoutMs;
  while (Date.now() < deadline) {
    try {
      const health = await requestJson("/api/health");
      if (health.status !== "ok") {
        return true;
      }
    } catch {
      return true;
    }
    await sleep(300);
  }
  return false;
}

function samePath(left, right) {
  const a = resolve(left);
  const b = resolve(right);
  return process.platform === "win32"
    ? a.toLowerCase() === b.toLowerCase()
    : a === b;
}

function logTail(path, count = 10) {
  if (!existsSync(path)) {
    return "";
  }
  try {
    const lines = readFileSync(path, "utf8").trimEnd().split(/\r?\n/);
    return lines.slice(-count).join("\n");
  } catch {
    return "";
  }
}

/** Write the pid file if possible; a missing or blocked path is not fatal. */
export function writePidFile(path, pid) {
  try {
    writeFileSync(path, `${pid}\n`, "utf8");
    return true;
  } catch {
    return false;
  }
}

function childExited(child) {
  return child.exitCode !== null || child.signalCode !== null;
}

async function reapFailedStartup(child, timeoutMs) {
  if (!child.pid || childExited(child)) {
    return true;
  }
  try {
    if (!child.kill()) {
      return childExited(child);
    }
  } catch {
    return childExited(child);
  }
  if (childExited(child)) {
    return true;
  }
  let timer;
  let onExit;
  const exited = new Promise((done) => {
    onExit = () => done(true);
    child.once("exit", onExit);
  });
  try {
    return await Promise.race([
      exited,
      new Promise((done) => {
        timer = setTimeout(() => done(false), timeoutMs);
      }),
    ]);
  } finally {
    clearTimeout(timer);
    child.removeListener("exit", onExit);
  }
}

/** Start `python -m server`, wait for health, and clean up when it fails. */
export async function startServer(python, cwd, env, pidPath, logPath, foreground = false, controls = {}) {
  const spawnProcess = controls.spawnProcess || spawn;
  const checkHealth = controls.checkHealth || waitForHealth;
  mkdirSync(dirname(pidPath), { recursive: true });
  let spawnError = null;
  let child;
  if (foreground) {
    child = spawnProcess(python, ["-m", "server"], {
      cwd,
      env,
      stdio: "inherit",
    });
    child.exitPromise = new Promise((done) => {
      child.on("exit", () => done());
    });
  } else {
    const log = openSync(logPath, "a");
    child = spawnProcess(python, ["-m", "server"], {
      cwd,
      env,
      detached: true,
      stdio: ["ignore", log, log],
    });
    child.unref();
    closeSync(log);
  }
  child.on("error", (error) => {
    spawnError = error;
  });
  const pidWritten = child.pid ? writePidFile(pidPath, child.pid) : false;
  if (child.pid && !pidWritten) {
    console.error(
      `warning: cannot write ${pidPath}; the server still runs, but 'stop' must use /api/shutdown`
    );
  }

  const ready = await checkHealth(45000, () => spawnError !== null);
  if (!ready) {
    const reaped = await reapFailedStartup(child, controls.reapTimeoutMs ?? 5000);
    if (reaped && pidWritten && existsSync(pidPath)) {
      try {
        unlinkSync(pidPath);
      } catch {
        // the pid file is optional
      }
    }
    const reason = spawnError
      ? `cannot start the role server: ${spawnError.message}`
      : "role server did not become healthy";
    let liveChild = "";
    if (!reaped) {
      const retained = writePidFile(pidPath, child.pid);
      liveChild = retained
        ? `; live child PID ${child.pid} remains; pid file retained at ${pidPath}`
        : `; live child PID ${child.pid} remains; cannot write its pid file at ${pidPath}`;
    }
    const tail = foreground ? "" : logTail(logPath);
    throw new Error(
      `${reason}${liveChild}; see ${logPath}${tail ? `\nlast log lines:\n${tail}` : ""}`
    );
  }
  return child;
}

async function noteUnregisteredProject(context, runtimeDir, cwd) {
  if (context.projectId) {
    return;
  }
  let projects;
  try {
    projects = await requestJson("/api/projects");
  } catch {
    return;
  }
  const registered = Array.isArray(projects)
    ? projects.some(
        (project) => project && project.root && samePath(project.root, cwd)
      )
    : false;
  if (!registered) {
    console.log(
      `note: ${cwd} is not registered with runtime ${runtimeDir}; run 'osp install ${cwd}' to register this project.`
    );
  }
}

async function serve(context, options = {}) {
  const foreground = Boolean(options.foreground);
  const cwd = resolve(process.cwd());
  let runtimeDir = null;
  if (context.runtimeDir && hasRuntime(context.runtimeDir)) {
    runtimeDir = context.runtimeDir;
  }
  if (!runtimeDir && process.env.OSP_RUNTIME_DIR) {
    const candidate = resolve(process.env.OSP_RUNTIME_DIR);
    if (hasRuntime(candidate)) {
      runtimeDir = candidate;
    }
  }
  if (!runtimeDir) {
    runtimeDir = discoverOspRuntime();
  }

  const port = runtimeDir
    ? runtimePort(readRuntimeJson(runtimeDir), process.env)
    : context.port;
  activeContext.port = port;

  const running = await waitForHealth(300);
  if (running) {
    console.log(`already running on ${apiBase(port)} (db ${running.db})`);
    return;
  }

  if (runtimeDir) {
    const env = {
      ...process.env,
      OSP_RUNTIME_DIR: runtimeDir,
      OSP_ROLE_PORT: String(port),
    };
    if (context.projectId) {
      env.OSP_PROJECT = context.projectId;
    }
    const child = await startServer(
      machinePython(runtimeDir),
      runtimeDir,
      env,
      machinePidFile(runtimeDir),
      machineLogFile(runtimeDir),
      foreground
    );
    console.log(
      `role server ready at ${runtimeDir} on ${apiBase(port)} (pid ${child.pid})`
    );
    if (foreground) {
      console.log("foreground — run 'osp stop' or press Ctrl+C to stop");
    }
    await noteUnregisteredProject(context, runtimeDir, cwd);
    if (foreground) {
      await child.exitPromise;
    }
    return;
  }

  if (existsSync(join(cwd, SERVER_ENTRY))) {
    const child = await startServer(
      pythonPath(),
      cwd,
      process.env,
      pidFile(),
      logFile(),
      foreground
    );
    console.log(`role server ready on ${apiBase(port)} (pid ${child.pid})`);
    if (foreground) {
      console.log("foreground — run 'osp stop' or press Ctrl+C to stop");
      await child.exitPromise;
    }
    return;
  }

  throw new Error(
    `no OSP runtime found: no runtime_dir, no OSP_RUNTIME_DIR, no 'osp' on PATH, and no server/__main__.py in ${cwd}. Register this project with 'osp install ${cwd}', or serve it from an installed runtime with 'osp serve --data ${cwd}'.`
  );
}

export async function stop(context, controls = {}) {
  const request = controls.requestJson || requestJson;
  const killProcess = controls.killProcess || process.kill.bind(process);
  const checkDown = controls.waitUntilDown || waitUntilDown;
  const pidPath = context.runtimeDir
    ? machinePidFile(context.runtimeDir)
    : pidFile();
  let asked = false;
  try {
    await request("/api/shutdown", { method: "POST" });
    asked = true;
  } catch {
    // fall back to the recorded pid below
  }

  if (!asked && existsSync(pidPath)) {
    const pid = Number.parseInt(readFileSync(pidPath, "utf8").trim(), 10);
    if (Number.isInteger(pid) && pid > 0) {
      try {
        killProcess(pid);
      } catch {
        // already gone
      }
    }
  }

  const down = await checkDown(5000);
  if (down && existsSync(pidPath)) {
    unlinkSync(pidPath);
  }
  console.log(down
    ? "role server stopped"
    : `role server did not stop; PID file retained for retry at ${pidPath}`
  );
  if (!down) {
    process.exitCode = 1;
  }
}

async function status(context) {
  const health = await waitForHealth(1000);
  if (!health) {
    if (context.runtimeDir) {
      console.log(
        `role server is not running (runtime ${context.runtimeDir}, port ${context.port})`
      );
    } else {
      console.log("role server is not running");
    }
    return;
  }
  if (context.runtimeDir) {
    const projects = await requestJson("/api/projects");
    const pidPath = machinePidFile(context.runtimeDir);
    const pid = existsSync(pidPath)
      ? readFileSync(pidPath, "utf8").trim()
      : "unknown";
    console.log(
      `runtime ${context.runtimeDir} port ${context.port} projects ${projects.length} (pid ${pid})`
    );
    return;
  }
  const pid = existsSync(pidFile())
    ? readFileSync(pidFile(), "utf8").trim()
    : "unknown";
  console.log(`running on ${apiBase(context.port)} (pid ${pid}), db ${health.db}`);
}

function takeMigrationLock(path) {
  mkdirSync(dirname(path), { recursive: true });
  try {
    writeFileSync(path, `${process.pid}\n`, { encoding: "utf8", flag: "wx" });
  } catch (error) {
    if (error.code === "EEXIST") {
      throw new Error(`REFUSED: migration lock already present at ${path}`);
    }
    throw error;
  }
}

function releaseMigrationLock(path) {
  try {
    unlinkSync(path);
  } catch {
    // the lock may already be gone
  }
}

function moveRolePath(root, from, to) {
  if (!existsSync(join(root, ".git"))) {
    renameSync(from, to);
    return;
  }
  let gitError = null;
  try {
    execFileSync("git", ["mv", relative(root, from), relative(root, to)], {
      cwd: root,
      stdio: ["ignore", "ignore", "pipe"],
    });
    return;
  } catch (error) {
    gitError = error;
  }
  try {
    renameSync(from, to);
  } catch (renameError) {
    const gitDetail = gitError.stderr
      ? String(gitError.stderr).trim()
      : gitError.message;
    throw new Error(
      `cannot move ${from} to ${to}: git mv failed (${gitDetail}); rename failed (${renameError.message})`
    );
  }
}

function restoreFromBackup(oldRole, newRole, oldLedger, newLedger, backupRoles, backupLedger) {
  rmSync(newRole, { recursive: true, force: true });
  rmSync(oldRole, { recursive: true, force: true });
  cpSync(backupRoles, oldRole, { recursive: true });
  rmSync(newLedger, { recursive: true, force: true });
  if (existsSync(backupLedger)) {
    rmSync(oldLedger, { recursive: true, force: true });
    cpSync(backupLedger, oldLedger, { recursive: true });
  }
}

async function renameRole(args, options) {
  const [oldId, newId] = args;
  if (!oldId || !newId) {
    throw new Error(
      "usage: roleloader rename-role <old> <new> [--project <id|path>] [--dry-run] [--yes]"
    );
  }
  for (const id of [oldId, newId]) {
    const problem = validateRoleId(id);
    if (problem) {
      throw new Error(problem);
    }
  }
  if (oldId === newId) {
    throw new Error("old and new role ids are the same");
  }

  const root = resolve(activeContext.projectRoot || process.cwd());
  const roles = await rolesDir(activeContext);
  const oldRole = join(roles, oldId);
  const newRole = join(roles, newId);
  if (!existsSync(oldRole)) {
    throw new Error(`REFUSED: role package not found at ${oldRole}`);
  }
  if (existsSync(newRole)) {
    throw new Error(`REFUSED: role package already exists at ${newRole}`);
  }
  const oldLedger = join(root, ".osp", "roles", oldId);
  const newLedger = join(root, ".osp", "roles", newId);
  if (existsSync(newLedger)) {
    throw new Error(`REFUSED: ledger already exists at ${newLedger}`);
  }

  // The dry run initializes the project and resyncs while the old package is
  // still in place; the plan below is the only thing it changes.
  const plan = await requestJson(
    `/api/roles/${encodeURIComponent(oldId)}/rename`,
    { method: "POST", body: { new_id: newId, dry_run: true } }
  );
  console.log(JSON.stringify(plan, null, 2));
  if (options["dry-run"]) {
    return;
  }
  if (!options.yes) {
    throw new Error("REFUSED: confirmation required; re-run with --yes");
  }

  const lockPath = join(root, ".osp", "roles.migration.lock");
  const stamp = new Date().toISOString().replace(/[:.]/g, "-");
  const backupRoot = join(root, ".osp", "migrations", `${stamp}-${oldId}`);
  const backupRoles = join(backupRoot, "roles");
  const backupLedger = join(backupRoot, "ledger");

  takeMigrationLock(lockPath);
  let backedUp = false;
  try {
    mkdirSync(backupRoot, { recursive: true });
    cpSync(oldRole, backupRoles, { recursive: true });
    if (existsSync(oldLedger)) {
      cpSync(oldLedger, backupLedger, { recursive: true });
    }
    backedUp = true;

    moveRolePath(root, oldRole, newRole);
    const tomlPath = join(newRole, "role.toml");
    writeFileSync(
      tomlPath,
      rewriteRoleId(readFileSync(tomlPath, "utf8"), newId),
      "utf8"
    );
    const skillPath = join(newRole, "SKILL.md");
    if (existsSync(skillPath)) {
      writeFileSync(
        skillPath,
        rewriteSkillReferences(readFileSync(skillPath, "utf8"), oldId, newId),
        "utf8"
      );
    }
    if (existsSync(oldLedger)) {
      moveRolePath(root, oldLedger, newLedger);
    }

    const result = await requestJson(
      `/api/roles/${encodeURIComponent(oldId)}/rename`,
      { method: "POST", body: { new_id: newId, dry_run: false } }
    );
    console.log(JSON.stringify(result, null, 2));
    console.log(`backup retained at ${backupRoot}`);
    console.log(
      `next: node scripts/roleloader.mjs request --role ${newId} --run <run-id> --task "Rename role id ${oldId} -> ${newId}" --message "Rename role ${oldId} to ${newId}" --files "roles/${newId}/role.toml,roles/${newId}/SKILL.md,.osp/roles/${newId}/worklog.jsonl,roles/${oldId}/role.toml,roles/${oldId}/SKILL.md,.osp/roles/${oldId}/worklog.jsonl" --evidence "<migration test output>"`
    );
  } catch (error) {
    if (backedUp) {
      restoreFromBackup(oldRole, newRole, oldLedger, newLedger, backupRoles, backupLedger);
    }
    throw error;
  } finally {
    releaseMigrationLock(lockPath);
  }
}

async function newRole(args, options) {
  const id = args[0];
  if (!id) {
    throw new Error("usage: roleloader new <role-id> [--name N] [--title T] [--icon I]");
  }
  const problem = validateRoleId(id);
  if (problem) {
    throw new Error(problem);
  }

  const target = join(await rolesDir(activeContext), id);
  if (existsSync(target)) {
    throw new Error(`role package already exists at ${target}`);
  }

  const files = packageFiles({
    id,
    name: options.name || id,
    title: options.title || "New Role",
    icon: options.icon || ICON_DEFAULT,
  });

  mkdirSync(target, { recursive: true });
  writeFileSync(join(target, "role.toml"), files.toml, "utf8");
  writeFileSync(join(target, "SKILL.md"), files.skill, "utf8");
  console.log(`created ${join(target, "role.toml")}`);
  console.log(`created ${join(target, "SKILL.md")}`);
}

async function syncRoles() {
  const report = await requestJson("/api/roles/sync", { method: "POST" });
  const roles = await requestJson("/api/roles");
  console.log(`added ${report.added}, updated ${report.updated}, warnings ${report.warnings.length}`);
  for (const warning of report.warnings) {
    console.error(`warning: ${warning}`);
  }
  for (const error of report.errors) {
    console.error(`error: ${error}`);
  }
  console.log(`${roles.length} roles, ${report.errors.length} errors`);
}

async function listRoles() {
  const roles = await requestJson("/api/roles");
  for (const role of roles) {
    console.log(`${role.icon} ${role.id.padEnd(18)} ${role.title} (${role.menu_count} menu)`);
  }
  console.log(`${roles.length} roles`);
}

async function loadRole(args, options) {
  const id = args[0];
  if (!id) {
    throw new Error("usage: roleloader load <role-id> [--json] [--prompt]");
  }
  const bundle = await requestJson(`/api/roles/${encodeURIComponent(id)}/activation`);
  if (options.json) {
    console.log(JSON.stringify(bundle, null, 2));
  } else if (options.prompt) {
    console.log(renderPrompt(bundle));
  } else {
    const profile = bundle.profile;
    console.log(`${profile.icon} ${profile.name} — ${profile.title} (${profile.id})`);
    console.log(profile.role);
    console.log(`menu: ${profile.menu.map((item) => item.code).join(", ") || "(none)"}`);
    console.log(`logs: ${bundle.worklogs.length}, adrs: ${bundle.adrs.length}`);
  }
}

function parseArgs(argv) {
  const positionals = [];
  const options = {};
  for (let index = 0; index < argv.length; index += 1) {
    const token = argv[index];
    if (token.startsWith("--")) {
      const key = token.slice(2);
      const next = argv[index + 1];
      if (next === undefined || next.startsWith("--")) {
        options[key] = true;
      } else {
        options[key] = next;
        index += 1;
      }
    } else {
      positionals.push(token);
    }
  }
  return { positionals, options };
}

function usage() {
  console.log(`roleloader — local role index and workflow control

  --project <id|path>      select a project (flag, OSP_PROJECT, ./.osp/config.json)

  list                     list roles from the server
  sync                     index roles/*/role.toml into the server
  load <id> [--json]       print a role activation bundle
  load <id> --prompt       print the bundle as a ready-to-use prompt
  new <id> [--name --title --icon]
                           create roles/<id>/ with role.toml and SKILL.md
  rename-role <old> <new> [--project <id|path>] [--dry-run] [--yes]
                           migrate a project role id, its ledger, logs,
                           requests, and runs in one transaction
  serve [--foreground]      start the server if it is not running; --foreground
                           keeps it in this terminal instead of detaching
  stop                     ask the server to shut down
  status                   report whether the server is running

  board [--json]           read the kanban board from the server
  board-add "task" [--spec path]
                           append a backlog row
  board-move <id> <status> move a row (backlog | doing | blocked | done)

  run-start --task "..." --roles dev,engineer [--server-started]
                           create a workflow run
  run-close <id> [--status completed|failed|blocked]
                           close a workflow run
  request --role <id> --task "..." --message "..." --files a,b
          [--run <id>] [--diff-summary "..."] [--evidence "..."]
                           create a pending commit request
  requests [--status pending|committed|rejected] [--role <id>] [--limit N]
                           list commit requests as JSON
  approve <id> [--note "..."]
                           approve a pending request (server commits)
  reject <id> [--note "..."]
                           reject a pending request (no git action)
  log --role <id> --summary "..." [--files a,b] [--commit <hash>]
      [--run <id>] [--date YYYY-MM-DD]
                           append a work log to the database and JSONL ledger`);
}

function requiredOption(options, key, usageText) {
  const value = options[key];
  if (typeof value !== "string" || !value.trim()) {
    throw new Error(`usage: ${usageText}`);
  }
  return value.trim();
}

async function startRun(options) {
  const task = requiredOption(
    options,
    "task",
    'roleloader run-start --task "..." --roles dev,engineer',
  );
  const roles = splitList(options.roles);
  if (roles.length === 0) {
    throw new Error(
      'usage: roleloader run-start --task "..." --roles dev,engineer',
    );
  }
  const run = await requestJson("/api/runs", {
    method: "POST",
    body: {
      task,
      roles,
      server_started: Boolean(options["server-started"]),
    },
  });
  console.log(JSON.stringify(run, null, 2));
}

async function closeRun(args, options) {
  const id = parseId(args[0]);
  if (!id) {
    throw new Error(
      "usage: roleloader run-close <id> [--status completed|failed|blocked]",
    );
  }
  const status = typeof options.status === "string" ? options.status : "completed";
  const run = await requestJson(`/api/runs/${id}/close`, {
    method: "POST",
    body: { status },
  });
  console.log(JSON.stringify(run, null, 2));
}

async function createRequest(options) {
  const role = requiredOption(
    options,
    "role",
    'roleloader request --role dev --task "..." --message "..." --files a,b',
  );
  const task = requiredOption(
    options,
    "task",
    'roleloader request --role dev --task "..." --message "..." --files a,b',
  );
  const message = requiredOption(
    options,
    "message",
    'roleloader request --role dev --task "..." --message "..." --files a,b',
  );
  const files = splitList(options.files);
  if (files.length === 0) {
    throw new Error(
      'usage: roleloader request --role dev --task "..." --message "..." --files a,b',
    );
  }
  const request = await requestJson("/api/commits/requests", {
    method: "POST",
    body: {
      role_id: role,
      task,
      message,
      files,
      diff_summary: typeof options["diff-summary"] === "string" ? options["diff-summary"] : "",
      evidence: typeof options.evidence === "string" ? options.evidence : "",
      run_id: parseId(options.run),
    },
  });
  console.log(JSON.stringify(request, null, 2));
}

async function listRequests(options) {
  const query = new URLSearchParams();
  if (typeof options.status === "string") query.set("status", options.status);
  if (typeof options.role === "string") query.set("role_id", options.role);
  query.set("limit", parseId(options.limit) ? String(parseId(options.limit)) : "50");
  const requests = await requestJson(`/api/commits/requests?${query.toString()}`);
  console.log(JSON.stringify(requests, null, 2));
}

async function approveRequest(args, options) {
  const id = parseId(args[0]);
  if (!id) {
    throw new Error('usage: roleloader approve <id> [--note "..."]');
  }
  const request = await requestJson(`/api/commits/requests/${id}/approve`, {
    method: "POST",
    body: { note: typeof options.note === "string" ? options.note : "" },
  });
  console.log(JSON.stringify(request, null, 2));
}

async function rejectRequest(args, options) {
  const id = parseId(args[0]);
  if (!id) {
    throw new Error('usage: roleloader reject <id> [--note "..."]');
  }
  const request = await requestJson(`/api/commits/requests/${id}/reject`, {
    method: "POST",
    body: { note: typeof options.note === "string" ? options.note : "" },
  });
  console.log(JSON.stringify(request, null, 2));
}

async function showBoard(options) {
  const board = await requestJson("/api/board");
  if (options.json) {
    console.log(JSON.stringify(board, null, 2));
    return;
  }
  for (const row of board.rows) {
    console.log(`${row.id}  ${row.status}  ${row.task}`);
  }
  const counts = board.counts;
  console.log(
    `backlog ${counts.backlog} · doing ${counts.doing} · blocked ${counts.blocked} · done ${counts.done}`,
  );
}

async function addBoardTask(positionals, options) {
  const task = positionals.join(" ").trim();
  if (!task) {
    throw new Error('usage: roleloader board-add "task" [--spec path]');
  }
  const row = await requestJson("/api/board/tasks", {
    method: "POST",
    body: {
      task,
      spec: typeof options.spec === "string" ? options.spec : "",
    },
  });
  console.log(`added ${row.id} '${row.task}' (${row.status})`);
}

async function moveBoardTask(positionals) {
  const [id, status] = positionals;
  if (!id || !status) {
    throw new Error("usage: roleloader board-move <id> <status>");
  }
  const row = await requestJson(
    `/api/board/tasks/${encodeURIComponent(id)}/move`,
    { method: "POST", body: { status } },
  );
  console.log(`moved ${row.id} -> ${row.status}`);
}

async function addLog(options) {
  const role = requiredOption(
    options,
    "role",
    'roleloader log --role dev --summary "..." [--files a,b] [--commit <hash>]',
  );
  const summary = requiredOption(
    options,
    "summary",
    'roleloader log --role dev --summary "..." [--files a,b] [--commit <hash>]',
  );
  const log = await requestJson("/api/worklogs", {
    method: "POST",
    body: {
      role_id: role,
      summary,
      files: splitList(options.files),
      commit_hash: typeof options.commit === "string" ? options.commit : null,
      run_id: parseId(options.run),
      date: typeof options.date === "string" ? options.date : null,
    },
  });
  console.log(JSON.stringify(log, null, 2));
}

async function main() {
  const [command, ...rest] = process.argv.slice(2);
  if (command === undefined || command === "--help" || command === "-h" || command === "help") {
    usage();
    return;
  }
  const { positionals, options } = parseArgs(rest);
  const context = applyProjectOptions(options);

  switch (command) {
    case "list":
      await listRoles();
      break;
    case "sync":
      await syncRoles();
      break;
    case "load":
      await loadRole(positionals, options);
      break;
    case "new":
      await newRole(positionals, options);
      break;
    case "rename-role":
      await renameRole(positionals, options);
      break;
    case "serve":
      await serve(context, options);
      break;
    case "stop":
      await stop(context);
      break;
    case "status":
      await status(context);
      break;
    case "board":
      await showBoard(options);
      break;
    case "board-add":
      await addBoardTask(positionals, options);
      break;
    case "board-move":
      await moveBoardTask(positionals);
      break;
    case "run-start":
      await startRun(options);
      break;
    case "run-close":
      await closeRun(positionals, options);
      break;
    case "request":
      await createRequest(options);
      break;
    case "requests":
      await listRequests(options);
      break;
    case "approve":
      await approveRequest(positionals, options);
      break;
    case "reject":
      await rejectRequest(positionals, options);
      break;
    case "log":
      await addLog(options);
      break;
    default:
      usage();
      process.exitCode = 1;
  }
}

const isMain =
  process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href;
if (isMain) {
  main().catch((error) => {
    console.error(`error: ${error.message}`);
    process.exitCode = 1;
  });
}
