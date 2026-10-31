import { api, errorMessage, setActiveProject } from "./api.js";
import { el, showBanner } from "./dom.js";
import type { ProjectEntry } from "./types.js";
import { renderBoard } from "./views/board.js";
import { renderModules } from "./views/modules.js";
import { renderRoles } from "./views/roles.js";
import { renderWorklogs } from "./views/worklogs.js";

type ViewName = "roles" | "logs" | "modules" | "board";

const VIEWS: Record<ViewName, (container: HTMLElement) => Promise<void>> = {
  roles: renderRoles,
  logs: renderWorklogs,
  modules: renderModules,
  board: renderBoard,
};

const PROJECT_KEY = "osp_project";

const view = document.getElementById("view") as HTMLElement;
const tabs = document.getElementById("tabs") as HTMLElement;
const projectSelect = document.getElementById("project") as HTMLSelectElement;
const statusDot = document.getElementById("status-dot") as HTMLElement;
const statusText = document.getElementById("status-text") as HTMLElement;

let renderToken = 0;
let hasProjects = true;

function currentView(): ViewName {
  const hash = window.location.hash.replace("#", "");
  if (hash === "roles" || hash === "logs" || hash === "modules" || hash === "board") return hash;
  return "roles";
}

function emptyRegistry(container: HTMLElement): void {
  const empty = el("div", "empty");
  empty.append(
    el("h3", "", "No projects registered"),
    el(
      "p",
      "",
      "Run python scripts/osp_install.py --target <project> --runtime-dir <dir> first, then reload.",
    ),
  );
  container.append(empty);
}

async function show(name: ViewName): Promise<void> {
  const token = ++renderToken;
  tabs.querySelectorAll<HTMLElement>("[data-view]").forEach((button) => {
    button.classList.toggle("active", button.dataset.view === name);
  });
  view.replaceChildren(el("p", "faint", "Loading…"));
  if (!hasProjects) {
    view.replaceChildren();
    emptyRegistry(view);
    return;
  }
  const nextView = document.createElement("div");
  try {
    await VIEWS[name](nextView);
  } catch (error) {
    if (token !== renderToken) return;
    const empty = el("div", "empty");
    empty.append(
      el("h3", "", "View failed to load"),
      el("p", "", errorMessage(error)),
    );
    nextView.replaceChildren(empty);
  }
  if (token !== renderToken) return;
  view.replaceChildren(...Array.from(nextView.childNodes));
}

function populateProjects(list: ProjectEntry[]): void {
  projectSelect.replaceChildren();
  hasProjects = list.length > 0;
  for (const entry of list) {
    const option = document.createElement("option");
    option.value = entry.id;
    option.textContent = entry.missing ? `${entry.name} (missing)` : entry.name;
    option.title = entry.root;
    projectSelect.append(option);
  }
  if (!hasProjects) {
    projectSelect.disabled = true;
    setActiveProject(null);
    return;
  }
  projectSelect.disabled = false;
  const saved = localStorage.getItem(PROJECT_KEY);
  const chosen = list.find((entry) => entry.id === saved) ?? list[0];
  projectSelect.value = chosen.id;
  setActiveProject(chosen.id);
}

async function loadProjects(): Promise<void> {
  try {
    populateProjects(await api.projects());
  } catch (error) {
    projectSelect.disabled = true;
    showBanner(`Could not load projects: ${errorMessage(error)}`);
  }
}

let healthRequestId = 0;

async function refreshHealth(): Promise<void> {
  const requestId = ++healthRequestId;
  try {
    const health = await api.health();
    if (requestId !== healthRequestId) return;
    statusDot.className = "status-dot ok";
    statusText.textContent = `ok · v${health.version}`;
    statusText.title = health.db;
  } catch {
    if (requestId !== healthRequestId) return;
    statusDot.className = "status-dot bad";
    statusText.textContent = "server offline";
    statusText.title = "Start it with: node scripts/roleloader.mjs serve";
  }
}

tabs.addEventListener("click", (event) => {
  const button = (event.target as HTMLElement).closest<HTMLButtonElement>("[data-view]");
  if (!button) return;
  const name = button.dataset.view as ViewName;
  if (window.location.hash === `#${name}`) {
    void show(name);
  } else {
    window.location.hash = name;
  }
});

projectSelect.addEventListener("change", () => {
  const id = projectSelect.value;
  localStorage.setItem(PROJECT_KEY, id);
  setActiveProject(id);
  void show(currentView());
});

window.addEventListener("hashchange", () => {
  void show(currentView());
});

async function boot(): Promise<void> {
  await refreshHealth();
  await loadProjects();
  await show(currentView());
}

void boot();
window.setInterval(() => void refreshHealth(), 15000);
