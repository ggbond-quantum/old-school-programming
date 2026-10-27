#!/usr/bin/env node
/**
 * roleloader — list, sync, load, create, and manage the local role server.
 *
 * Built-in Node modules only. All server calls go to 127.0.0.1.
 */
import { closeSync, existsSync, mkdirSync, openSync, readFileSync, unlinkSync, writeFileSync } from "node:fs";
import { spawn } from "node:child_process";
import { request as httpRequest } from "node:http";
import { join, resolve } from "node:path";
import { pathToFileURL } from "node:url";

const DEFAULT_PORT = "6666";
const ICON_DEFAULT = "🤖";

export function apiBase(port = process.env.OSP_ROLE_PORT || DEFAULT_PORT) {
  return `http://127.0.0.1:${port}`;
}

export function validateRoleId(id) {
  if (/^[a-z0-9][a-z0-9-]*$/.test(id)) {
    return null;
  }
  return "role id must use lowercase letters, digits, and hyphens (no leading hyphen)";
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

function requestJson(path, options = {}) {
  const url = new URL(apiBase() + path);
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
          `cannot reach the role server at ${apiBase()}; start it with 'node scripts/roleloader.mjs serve'`
        )
      );
    });
    if (payload) {
      request.write(payload);
    }
    request.end();
  });
}

function rolesDir() {
  return process.env.OSP_ROLES_DIR || resolve(process.cwd(), "roles");
}

function pidFile() {
  return resolve(process.cwd(), ".osp", "role-server.pid");
}

function logFile() {
  return resolve(process.cwd(), ".osp", "role-server.log");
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

function sleep(milliseconds) {
  return new Promise((done) => setTimeout(done, milliseconds));
}

async function waitForHealth(timeoutMs) {
  const deadline = Date.now() + timeoutMs;
  while (Date.now() < deadline) {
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

async function serve() {
  const running = await waitForHealth(300);
  if (running) {
    console.log(`already running on ${apiBase()} (db ${running.db})`);
    return;
  }

  mkdirSync(resolve(process.cwd(), ".osp"), { recursive: true });
  const log = openSync(logFile(), "a");
  const child = spawn(pythonPath(), ["-m", "server"], {
    cwd: process.cwd(),
    env: process.env,
    detached: true,
    stdio: ["ignore", log, log],
  });
  child.unref();
  writeFileSync(pidFile(), `${child.pid}\n`, "utf8");
  closeSync(log);

  const ready = await waitForHealth(45000);
  if (!ready) {
    throw new Error(`server did not become healthy; see ${logFile()}`);
  }
  console.log(`role server ready on ${apiBase()} (pid ${child.pid})`);
}

async function stop() {
  let asked = false;
  try {
    await requestJson("/api/shutdown", { method: "POST" });
    asked = true;
  } catch {
    // fall back to the recorded pid below
  }

  if (!asked && existsSync(pidFile())) {
    const pid = Number.parseInt(readFileSync(pidFile(), "utf8").trim(), 10);
    if (Number.isInteger(pid) && pid > 0) {
      try {
        process.kill(pid);
      } catch {
        // already gone
      }
    }
  }

  const down = await waitUntilDown(5000);
  if (existsSync(pidFile())) {
    unlinkSync(pidFile());
  }
  console.log(down ? "role server stopped" : "role server did not stop");
  if (!down) {
    process.exitCode = 1;
  }
}

async function status() {
  const health = await waitForHealth(1000);
  if (!health) {
    console.log("role server is not running");
    return;
  }
  const pid = existsSync(pidFile())
    ? readFileSync(pidFile(), "utf8").trim()
    : "unknown";
  console.log(`running on ${apiBase()} (pid ${pid}), db ${health.db}`);
}

function newRole(args, options) {
  const id = args[0];
  if (!id) {
    throw new Error("usage: roleloader new <role-id> [--name N] [--title T] [--icon I]");
  }
  const problem = validateRoleId(id);
  if (problem) {
    throw new Error(problem);
  }

  const target = join(rolesDir(), id);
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
  console.log(`roleloader — local role index

  list                     list roles from the server
  sync                     index roles/*/role.toml into the server
  load <id> [--json]       print a role activation bundle
  load <id> --prompt       print the bundle as a ready-to-use prompt
  new <id> [--name --title --icon]
                           create roles/<id>/ with role.toml and SKILL.md
  serve                    start the server if it is not running
  stop                     ask the server to shut down
  status                   report whether the server is running`);
}

async function main() {
  const [command, ...rest] = process.argv.slice(2);
  const { positionals, options } = parseArgs(rest);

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
      newRole(positionals, options);
      break;
    case "serve":
      await serve();
      break;
    case "stop":
      await stop();
      break;
    case "status":
      await status();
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
