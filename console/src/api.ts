import type {
  ActivationBundle,
  BoardData,
  BoardRow,
  BoardStatus,
  Health,
  ModuleData,
  ProjectEntry,
  Role,
  RoleDetail,
  Worklog,
} from "./types.js";

let activeProjectId: string | null = null;

export function setActiveProject(id: string | null): void {
  activeProjectId = id && id.trim() ? id : null;
}

export function projectQuery(path: string, id: string | null): string {
  if (!id) return path;
  const separator = path.includes("?") ? "&" : "?";
  return `${path}${separator}project=${encodeURIComponent(id)}`;
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(path, {
    headers: { accept: "application/json" },
    ...init,
  });
  if (!response.ok) {
    const detail = (await response.text()).slice(0, 240);
    throw new Error(`${response.status} ${path} — ${detail || "request failed"}`);
  }
  return (await response.json()) as T;
}

export const api = {
  health(): Promise<Health> {
    return request<Health>(projectQuery("/api/health", activeProjectId));
  },

  projects(): Promise<ProjectEntry[]> {
    return request<ProjectEntry[]>("/api/projects");
  },

  roles(): Promise<Role[]> {
    return request<Role[]>(projectQuery("/api/roles", activeProjectId));
  },

  role(roleId: string): Promise<RoleDetail> {
    return request<RoleDetail>(
      projectQuery(`/api/roles/${encodeURIComponent(roleId)}`, activeProjectId),
    );
  },

  activation(roleId: string): Promise<ActivationBundle> {
    return request<ActivationBundle>(
      projectQuery(
        `/api/roles/${encodeURIComponent(roleId)}/activation`,
        activeProjectId,
      ),
    );
  },

  worklogs(params: { roleId?: string; limit?: number; offset?: number } = {}): Promise<Worklog[]> {
    const query = new URLSearchParams();
    if (params.roleId) query.set("role_id", params.roleId);
    query.set("limit", String(params.limit ?? 200));
    query.set("offset", String(params.offset ?? 0));
    return request<Worklog[]>(
      projectQuery(`/api/worklogs?${query.toString()}`, activeProjectId),
    );
  },

  async allWorklogs(): Promise<Worklog[]> {
    const pageSize = 200;
    const logs: Worklog[] = [];
    for (let offset = 0; ; offset += pageSize) {
      const page = await api.worklogs({ limit: pageSize, offset });
      logs.push(...page);
      if (page.length < pageSize) return logs;
    }
  },

  modules(): Promise<ModuleData> {
    return request<ModuleData>(projectQuery("/api/modules", activeProjectId));
  },

  refreshModules(): Promise<ModuleData> {
    return request<ModuleData>(projectQuery("/api/modules/refresh", activeProjectId), {
      method: "POST",
    });
  },

  board(): Promise<BoardData> {
    return request<BoardData>(projectQuery("/api/board", activeProjectId));
  },

  addBoardTask(task: string, spec: string): Promise<BoardRow> {
    return request<BoardRow>(projectQuery("/api/board/tasks", activeProjectId), {
      method: "POST",
      headers: { accept: "application/json", "content-type": "application/json" },
      body: JSON.stringify({ task, spec }),
    });
  },

  moveBoardTask(id: string, status: BoardStatus): Promise<BoardRow> {
    return request<BoardRow>(
      projectQuery(
        `/api/board/tasks/${encodeURIComponent(id)}/move`,
        activeProjectId,
      ),
      {
        method: "POST",
        headers: { accept: "application/json", "content-type": "application/json" },
        body: JSON.stringify({ status }),
      },
    );
  },
};

export function errorMessage(error: unknown): string {
  if (error instanceof Error) return error.message;
  return String(error);
}
