import type { Role, Worklog } from "./types.js";

export interface GraphNode {
  id: string;
  kind: "role" | "log";
  label: string;
  role_id: string;
  date: string;
  summary: string;
  files: string[];
  commit_hash: string | null;
  degree: number;
  x: number;
  y: number;
  vx: number;
  vy: number;
}

export interface GraphLink {
  source: string;
  target: string;
  kind: "role" | "file" | "date";
}

export interface Graph {
  nodes: GraphNode[];
  links: GraphLink[];
}

export function seedUnit(key: string): number {
  let sum = 0;
  for (let i = 0; i < key.length; i += 1) {
    sum = (sum + key.charCodeAt(i) * (i + 7)) % 1000003;
  }
  return sum / 1000003;
}

function logNodeId(log: Worklog): string {
  return `log:${log.id}`;
}

function shortSummary(summary: string): string {
  const text = summary.trim();
  return text.length > 28 ? `${text.slice(0, 27)}…` : text;
}

export function buildConstellation(logs: Worklog[], roles: Role[]): Graph {
  const roleById = new Map(roles.map((role) => [role.id, role]));
  const usedRoles = [...new Set(logs.map((log) => log.role_id))].sort();

  const nodes: GraphNode[] = [];
  for (const roleId of usedRoles) {
    const role = roleById.get(roleId);
    nodes.push({
      id: `role:${roleId}`,
      kind: "role",
      label: role ? `${role.icon} ${role.name}` : roleId,
      role_id: roleId,
      date: "",
      summary: role ? role.title : roleId,
      files: [],
      commit_hash: null,
      degree: 0,
      x: 0,
      y: 0,
      vx: 0,
      vy: 0,
    });
  }

  for (const log of logs) {
    nodes.push({
      id: logNodeId(log),
      kind: "log",
      label: shortSummary(log.summary),
      role_id: log.role_id,
      date: log.date,
      summary: log.summary,
      files: log.files,
      commit_hash: log.commit_hash,
      degree: 0,
      x: 0,
      y: 0,
      vx: 0,
      vy: 0,
    });
  }

  const links: GraphLink[] = [];
  const seen = new Set<string>();
  const addLink = (source: string, target: string, kind: GraphLink["kind"]): void => {
    if (source === target) return;
    const key = source < target ? `${source}|${target}` : `${target}|${source}`;
    if (seen.has(key)) return;
    seen.add(key);
    links.push({ source, target, kind });
  };

  for (const log of logs) {
    addLink(logNodeId(log), `role:${log.role_id}`, "role");
  }

  const byFile = new Map<string, string[]>();
  for (const log of logs) {
    for (const file of log.files) {
      const holders = byFile.get(file) ?? [];
      holders.push(logNodeId(log));
      byFile.set(file, holders);
    }
  }
  for (const holders of byFile.values()) {
    const unique = [...new Set(holders)].sort();
    for (let i = 1; i < unique.length && i <= 5; i += 1) {
      addLink(unique[i - 1], unique[i], "file");
    }
  }

  const byDate = new Map<string, string[]>();
  for (const log of logs) {
    const holders = byDate.get(log.date) ?? [];
    holders.push(logNodeId(log));
    byDate.set(log.date, holders);
  }
  for (const holders of byDate.values()) {
    const unique = [...new Set(holders)].sort();
    for (let i = 1; i < unique.length && i <= 6; i += 1) {
      addLink(unique[i - 1], unique[i], "date");
    }
  }

  const degree = new Map<string, number>();
  for (const link of links) {
    degree.set(link.source, (degree.get(link.source) ?? 0) + 1);
    degree.set(link.target, (degree.get(link.target) ?? 0) + 1);
  }
  for (const node of nodes) {
    node.degree = degree.get(node.id) ?? 0;
  }

  return { nodes, links };
}

export function positionNodes(nodes: GraphNode[], width: number, height: number): void {
  const cx = width / 2;
  const cy = height / 2;
  const size = Math.min(width, height);
  const hubs = nodes.filter((node) => node.kind === "role");
  const logs = nodes.filter((node) => node.kind === "log");

  const hubAngle = new Map<string, number>();
  hubs.forEach((hub, index) => {
    const angle = (Math.PI * 2 * index) / Math.max(1, hubs.length) - Math.PI / 2;
    hubAngle.set(hub.role_id, angle);
    hub.x = cx + Math.cos(angle) * size * 0.16;
    hub.y = cy + Math.sin(angle) * size * 0.16;
    hub.vx = 0;
    hub.vy = 0;
  });

  logs.forEach((log, index) => {
    const base = hubAngle.get(log.role_id) ?? (Math.PI * 2 * index) / Math.max(1, logs.length);
    const spread = (seedUnit(`${log.id}:${index}`) - 0.5) * 1.5;
    const radius = size * 0.34 + seedUnit(`${log.id}:r`) * size * 0.08;
    log.x = cx + Math.cos(base + spread) * radius;
    log.y = cy + Math.sin(base + spread) * radius;
    log.vx = 0;
    log.vy = 0;
  });
}

export function simulate(
  nodes: GraphNode[],
  links: GraphLink[],
  width: number,
  height: number,
  ticks = 220,
): void {
  if (nodes.length === 0) return;
  const index = new Map(nodes.map((node) => [node.id, node]));
  const cx = width / 2;
  const cy = height / 2;
  const area = Math.max(1, width * height);
  const k = Math.sqrt(area / nodes.length) * 0.55;
  const margin = 56;

  for (let tick = 0; tick < ticks; tick += 1) {
    for (let i = 0; i < nodes.length; i += 1) {
      for (let j = i + 1; j < nodes.length; j += 1) {
        const a = nodes[i];
        const b = nodes[j];
        let dx = b.x - a.x;
        let dy = b.y - a.y;
        let distanceSq = dx * dx + dy * dy;
        if (distanceSq < 1) {
          dx = (seedUnit(`${a.id}:${b.id}`) - 0.5) * 2;
          dy = (seedUnit(`${b.id}:${a.id}`) - 0.5) * 2;
          distanceSq = dx * dx + dy * dy || 1;
        }
        const distance = Math.sqrt(distanceSq);
        const force = (k * k) / distanceSq;
        const fx = (dx / distance) * force;
        const fy = (dy / distance) * force;
        a.vx -= fx;
        a.vy -= fy;
        b.vx += fx;
        b.vy += fy;
      }
    }

    for (const link of links) {
      const source = index.get(link.source);
      const target = index.get(link.target);
      if (!source || !target) continue;
      const length = link.kind === "role" ? k * 0.55 : link.kind === "file" ? k * 0.8 : k;
      const dx = target.x - source.x;
      const dy = target.y - source.y;
      const distance = Math.sqrt(dx * dx + dy * dy) || 1;
      const force = (distance - length) * 0.03;
      const fx = (dx / distance) * force;
      const fy = (dy / distance) * force;
      source.vx += fx;
      source.vy += fy;
      target.vx -= fx;
      target.vy -= fy;
    }

    for (const node of nodes) {
      node.vx += (cx - node.x) * 0.0025;
      node.vy += (cy - node.y) * 0.0025;
      node.vx *= 0.82;
      node.vy *= 0.82;
      node.x = Math.max(margin, Math.min(width - margin, node.x + node.vx));
      node.y = Math.max(margin, Math.min(height - margin, node.y + node.vy));
    }
  }
}
