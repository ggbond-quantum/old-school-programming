import type {
  ActivationBundle,
  BoardData,
  BoardRow,
  BoardStatus,
  Health,
  ModuleData,
  Role,
  RoleDetail,
  Worklog,
} from "./types.js";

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
    return request<Health>("/api/health");
  },

  roles(): Promise<Role[]> {
    return request<Role[]>("/api/roles");
  },

  role(roleId: string): Promise<RoleDetail> {
    return request<RoleDetail>(`/api/roles/${encodeURIComponent(roleId)}`);
  },

  activation(roleId: string): Promise<ActivationBundle> {
    return request<ActivationBundle>(
      `/api/roles/${encodeURIComponent(roleId)}/activation`,
    );
  },

  worklogs(params: { roleId?: string; limit?: number; offset?: number } = {}): Promise<Worklog[]> {
    const query = new URLSearchParams();
    if (params.roleId) query.set("role_id", params.roleId);
    query.set("limit", String(params.limit ?? 200));
    query.set("offset", String(params.offset ?? 0));
    return request<Worklog[]>(`/api/worklogs?${query.toString()}`);
  },

  modules(): Promise<ModuleData> {
    return request<ModuleData>("/api/modules");
  },

  refreshModules(): Promise<ModuleData> {
    return request<ModuleData>("/api/modules/refresh", { method: "POST" });
  },

  board(): Promise<BoardData> {
    return request<BoardData>("/api/board");
  },

  addBoardTask(task: string, spec: string): Promise<BoardRow> {
    return request<BoardRow>("/api/board/tasks", {
      method: "POST",
      headers: { accept: "application/json", "content-type": "application/json" },
      body: JSON.stringify({ task, spec }),
    });
  },

  moveBoardTask(id: string, status: BoardStatus): Promise<BoardRow> {
    return request<BoardRow>(`/api/board/tasks/${encodeURIComponent(id)}/move`, {
      method: "POST",
      headers: { accept: "application/json", "content-type": "application/json" },
      body: JSON.stringify({ status }),
    });
  },
};

export function errorMessage(error: unknown): string {
  if (error instanceof Error) return error.message;
  return String(error);
}
