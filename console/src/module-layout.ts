import type { ModuleNode } from "./types.js";
import { seedUnit } from "./graph.js";

export interface ModulePoint {
  module: ModuleNode;
  x: number;
  y: number;
  radius: number;
}

export interface CommunityHull {
  id: number;
  label: string;
  x: number;
  y: number;
  radius: number;
}

export interface ModuleLayout {
  nodes: ModulePoint[];
  hulls: CommunityHull[];
  isolated: ModuleNode[];
}

export function buildModuleLayout(
  modules: ModuleNode[],
  width: number,
  height: number,
): ModuleLayout {
  const connected = modules.filter((module) => module.isolated === 0);
  const isolated = modules.filter((module) => module.isolated !== 0);

  const groups = new Map<number, ModuleNode[]>();
  for (const module of connected) {
    const key = module.community ?? -1;
    const members = groups.get(key) ?? [];
    members.push(module);
    groups.set(key, members);
  }

  const ordered = [...groups.entries()].sort((a, b) => b[1].length - a[1].length);
  const cx = width / 2;
  const cy = height / 2;
  const hulls: CommunityHull[] = [];
  const nodes: ModulePoint[] = [];
  const radiusOf = (count: number): number => 40 + Math.sqrt(count) * 34;

  const centers = ordered.map((_group, index) => {
    if (ordered.length === 1) return { x: cx, y: cy };
    const angle = (Math.PI * 2 * index) / ordered.length - Math.PI / 2;
    return {
      x: cx + Math.cos(angle) * width * 0.33,
      y: cy + Math.sin(angle) * height * 0.32,
    };
  });
  const radii = ordered.map(([, members]) => radiusOf(members.length));

  for (let iteration = 0; iteration < 60; iteration += 1) {
    for (let i = 0; i < centers.length; i += 1) {
      for (let j = i + 1; j < centers.length; j += 1) {
        let dx = centers[j].x - centers[i].x;
        let dy = centers[j].y - centers[i].y;
        let distance = Math.hypot(dx, dy);
        const minimum = radii[i] + radii[j] + 26;
        if (distance < minimum) {
          if (distance < 1) {
            const angle = seedUnit(`${i}:${j}`) * Math.PI * 2;
            dx = Math.cos(angle);
            dy = Math.sin(angle);
            distance = 1;
          }
          const push = (minimum - distance) / 2;
          centers[i].x -= (dx / distance) * push;
          centers[i].y -= (dy / distance) * push;
          centers[j].x += (dx / distance) * push;
          centers[j].y += (dy / distance) * push;
        }
      }
    }
    for (let i = 0; i < centers.length; i += 1) {
      centers[i].x = Math.max(radii[i] + 16, Math.min(width - radii[i] - 16, centers[i].x));
      centers[i].y = Math.max(radii[i] + 26, Math.min(height - radii[i] - 40, centers[i].y));
    }
  }

  ordered.forEach(([community, members], groupIndex) => {
    const center = centers[groupIndex];
    const ring = radii[groupIndex] * 0.8;
    const sorted = [...members].sort(
      (a, b) => b.degree - a.degree || a.module.localeCompare(b.module),
    );

    let maxDistance = 0;
    sorted.forEach((module, memberIndex) => {
      const memberAngle =
        (Math.PI * 2 * memberIndex) / Math.max(1, sorted.length) +
        (seedUnit(module.module) - 0.5) * 0.7;
      const radius = ring * (0.62 + seedUnit(`${module.module}:r`) * 0.38);
      const x = center.x + Math.cos(memberAngle) * radius;
      const y = center.y + Math.sin(memberAngle) * radius;
      maxDistance = Math.max(maxDistance, Math.hypot(x - center.x, y - center.y));
      nodes.push({
        module,
        x,
        y,
        radius: 4 + Math.min(11, Math.sqrt(Math.max(0, module.degree)) * 2.2),
      });
    });

    hulls.push({
      id: community,
      label: `community ${community}`,
      x: center.x,
      y: center.y,
      radius: Math.max(radii[groupIndex] * 0.9, maxDistance + 30),
    });
  });

  return { nodes, hulls, isolated };
}
