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
        return request("/api/health");
    },
    roles() {
        return request("/api/roles");
    },
    role(roleId) {
        return request(`/api/roles/${encodeURIComponent(roleId)}`);
    },
    activation(roleId) {
        return request(`/api/roles/${encodeURIComponent(roleId)}/activation`);
    },
    worklogs(params = {}) {
        const query = new URLSearchParams();
        if (params.roleId)
            query.set("role_id", params.roleId);
        query.set("limit", String(params.limit ?? 200));
        query.set("offset", String(params.offset ?? 0));
        return request(`/api/worklogs?${query.toString()}`);
    },
    modules() {
        return request("/api/modules");
    },
    refreshModules() {
        return request("/api/modules/refresh", { method: "POST" });
    },
};
export function errorMessage(error) {
    if (error instanceof Error)
        return error.message;
    return String(error);
}
