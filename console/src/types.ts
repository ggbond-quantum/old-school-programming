export interface Role {
  id: string;
  name: string;
  title: string;
  icon: string;
  role: string;
  identity: string;
  communication_style: string;
  principles: string[];
  menu_count: number;
  source_path: string;
  updated_at: string;
}

export interface MenuItem {
  code: string;
  description: string;
  skill?: string | null;
  prompt?: string | null;
  capability?: string | null;
}

export interface RoleDetail extends Role {
  activation: {
    prepend: string[];
    append: string[];
    persistent_facts: string[];
  };
  menu: MenuItem[];
}

export interface Worklog {
  id: number;
  role_id: string;
  date: string;
  summary: string;
  files: string[];
  commit_hash: string | null;
  run_id: number | null;
  created_at: string;
}

export interface AdrEntry {
  name: string;
  title: string;
  path: string;
}

export interface ActivationBundle {
  profile: RoleDetail;
  skill_md: string;
  worklogs: Worklog[];
  adrs: AdrEntry[];
  context_excerpt: string;
}

export interface ProjectEntry {
  id: string;
  name: string;
  root: string;
  added_at?: string | null;
  missing?: boolean;
}

export interface Health {
  status: string;
  version: string;
  db: string;
  mode?: string;
  runtime_dir?: string | null;
  projects?: number;
}

export interface ModuleNode {
  module: string;
  purpose: string;
  community: number | null;
  rank: number;
  degree: number;
  isolated: number;
  path: string;
}

export interface ModuleEdge {
  source: string;
  target: string;
}

export interface ModuleSnapshot {
  id: number;
  generated_at: string;
  source: string;
  node_count: number;
  edge_count: number;
  isolated_count: number;
  receipt: string;
}

export interface ModuleData {
  snapshot: ModuleSnapshot | null;
  modules: ModuleNode[];
  edges: ModuleEdge[];
}

export type BoardStatus = "backlog" | "doing" | "blocked" | "done";

export interface BoardRow {
  id: string;
  task: string;
  status: string;
  spec: string;
  updated: string;
  note: string;
}

export type BoardCounts = Record<BoardStatus, number>;

export interface BoardData {
  rows: BoardRow[];
  counts: BoardCounts;
}
