let activeProjectId = null;
export function setActiveProject(id) {
    activeProjectId = id && id.trim() ? id : null;
}
export function projectQuery(path, id) {
    if (!id)
        return path;
    const separator = path.includes("?") ? "&" : "?";
    return `${path}${separator}project=${encodeURIComponent(id)}`;
}
async function request(path, init) {
    const response = await fetch(path, {
        headers: { accept: "application/json" },
        ...init,
    });
    if (!response.ok) {
        const detail = (await response.text()).slice(0, 240);
        throw new Error(`${response.status} ${path} — ${detail || "request failed"}`);
    }
    return (await response.json());
}
export const api = {
    health() {
        return request(projectQuery("/api/health", activeProjectId));
    },
    projects() {
        return request("/api/projects");
    },
    roles() {
        return request(projectQuery("/api/roles", activeProjectId));
    },
    role(roleId) {
        return request(projectQuery(`/api/roles/${encodeURIComponent(roleId)}`, activeProjectId));
    },
    activation(roleId) {
        return request(projectQuery(`/api/roles/${encodeURIComponent(roleId)}/activation`, activeProjectId));
    },
    worklogs(params = {}) {
        const query = new URLSearchParams();
        if (params.roleId)
            query.set("role_id", params.roleId);
        query.set("limit", String(params.limit ?? 200));
        query.set("offset", String(params.offset ?? 0));
        return request(projectQuery(`/api/worklogs?${query.toString()}`, activeProjectId));
    },
    async allWorklogs() {
        const pageSize = 200;
        const logs = [];
        for (let offset = 0;; offset += pageSize) {
            const page = await api.worklogs({ limit: pageSize, offset });
            logs.push(...page);
            if (page.length < pageSize)
                return logs;
        }
    },
    modules() {
        return request(projectQuery("/api/modules", activeProjectId));
    },
    refreshModules() {
        return request(projectQuery("/api/modules/refresh", activeProjectId), {
            method: "POST",
        });
    },
    board() {
        return request(projectQuery("/api/board", activeProjectId));
    },
    addBoardTask(task, spec) {
        return request(projectQuery("/api/board/tasks", activeProjectId), {
            method: "POST",
            headers: { accept: "application/json", "content-type": "application/json" },
            body: JSON.stringify({ task, spec }),
        });
    },
    moveBoardTask(id, status) {
        return request(projectQuery(`/api/board/tasks/${encodeURIComponent(id)}/move`, activeProjectId), {
            method: "POST",
            headers: { accept: "application/json", "content-type": "application/json" },
            body: JSON.stringify({ status }),
        });
    },
};
export function errorMessage(error) {
    if (error instanceof Error)
        return error.message;
    return String(error);
}
