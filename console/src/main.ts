import { api, errorMessage } from "./api.js";
import { el } from "./dom.js";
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

const view = document.getElementById("view") as HTMLElement;
const tabs = document.getElementById("tabs") as HTMLElement;
const statusDot = document.getElementById("status-dot") as HTMLElement;
const statusText = document.getElementById("status-text") as HTMLElement;

let renderToken = 0;

function currentView(): ViewName {
  const hash = window.location.hash.replace("#", "");
  if (hash === "roles" || hash === "logs" || hash === "modules" || hash === "board") return hash;
  return "roles";
}

async function show(name: ViewName): Promise<void> {
  const token = ++renderToken;
  tabs.querySelectorAll<HTMLElement>("[data-view]").forEach((button) => {
    button.classList.toggle("active", button.dataset.view === name);
  });
  view.replaceChildren(el("p", "faint", "Loading…"));
  try {
    await VIEWS[name](view);
  } catch (error) {
    view.replaceChildren();
    const empty = el("div", "empty");
    empty.append(
      el("h3", "", "View failed to load"),
      el("p", "", errorMessage(error)),
    );
    view.append(empty);
  }
  if (token !== renderToken) return;
}

async function refreshHealth(): Promise<void> {
  try {
    const health = await api.health();
    statusDot.className = "status-dot ok";
    statusText.textContent = `ok · v${health.version}`;
    statusText.title = health.db;
  } catch {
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

window.addEventListener("hashchange", () => {
  void show(currentView());
});

void refreshHealth();
window.setInterval(() => void refreshHealth(), 15000);
void show(currentView());
