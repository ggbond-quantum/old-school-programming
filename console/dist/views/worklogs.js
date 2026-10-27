import { api, errorMessage } from "../api.js";
import { clear, el, showBanner } from "../dom.js";
import { roleColorMap } from "../palette.js";
import { mountConstellation } from "./constellation-view.js";
function roleLabel(roles, roleId) {
    const role = roles.get(roleId);
    return role ? `${role.icon} ${role.name}` : roleId;
}
function renderList(container, logs, roles, colors) {
    clear(container);
    if (logs.length === 0) {
        const empty = el("div", "empty");
        empty.append(el("h3", "", "No work logs match"), el("p", "", "Record work through POST /api/worklogs, or clear the filters."));
        container.append(empty);
        return;
    }
    const wrap = el("div", "table-wrap");
    const table = el("table", "log-table");
    const header = el("tr");
    ["Date", "Role", "Summary", "Files", "Commit"].forEach((label) => header.append(el("th", "", label)));
    table.append(header);
    for (const log of logs) {
        const row = el("tr");
        row.append(el("td", "mono", log.date));
        const roleCell = el("td");
        const chip = el("span", "role-chip");
        const dot = el("span", "legend-swatch");
        dot.style.background = colors.get(log.role_id) ?? "#7aa2f7";
        chip.append(dot, el("span", "", roleLabel(roles, log.role_id)));
        roleCell.append(chip);
        row.append(roleCell);
        row.append(el("td", "", log.summary));
        const filesCell = el("td");
        if (log.files.length) {
            const chips = el("div", "file-chips");
            log.files.slice(0, 3).forEach((file) => chips.append(el("span", "file-chip", file)));
            if (log.files.length > 3) {
                chips.append(el("span", "file-chip", `+${log.files.length - 3}`));
            }
            filesCell.append(chips);
        }
        else {
            filesCell.append(el("span", "faint", "—"));
        }
        row.append(filesCell);
        const commitCell = el("td");
        if (log.commit_hash) {
            const commit = el("span", "commit", log.commit_hash.slice(0, 8));
            commit.title = log.commit_hash;
            commitCell.append(commit);
        }
        else {
            commitCell.append(el("span", "faint", "—"));
        }
        row.append(commitCell);
        table.append(row);
    }
    wrap.append(table);
    container.append(wrap);
}
export async function renderWorklogs(container) {
    clear(container);
    const head = el("div", "view-head");
    const titles = el("div", "view-title");
    titles.append(el("h2", "", "Work logs"), el("p", "", "Every role writes an append-only log. Switch between the list and the constellation to see who touched what, when."));
    head.append(titles);
    container.append(head);
    let roles;
    let logs;
    try {
        [roles, logs] = await Promise.all([api.roles(), api.worklogs({ limit: 200 })]);
    }
    catch (error) {
        showBanner(`Could not load work logs: ${errorMessage(error)}`);
        const empty = el("div", "empty");
        empty.append(el("h3", "", "Work logs unavailable"), el("p", "", "Start the role server with `node scripts/roleloader.mjs serve`, then reload."));
        container.append(empty);
        return;
    }
    const roleById = new Map(roles.map((role) => [role.id, role]));
    const colors = roleColorMap(roles.map((role) => role.id));
    let roleFilter = "";
    let search = "";
    let mode = "list";
    let disposeGraph = null;
    const toolbar = el("div", "toolbar");
    const roleField = el("label", "field");
    roleField.append(el("span", "", "Role"));
    const roleSelect = el("select");
    const allOption = el("option", "", "All roles");
    allOption.value = "";
    roleSelect.append(allOption);
    for (const role of roles) {
        const option = el("option", "", `${role.icon} ${role.name}`);
        option.value = role.id;
        roleSelect.append(option);
    }
    roleField.append(roleSelect);
    const searchField = el("label", "field");
    searchField.append(el("span", "", "Search"));
    const searchInput = el("input");
    searchInput.type = "search";
    searchInput.placeholder = "summary, file, commit…";
    searchField.append(searchInput);
    const segmented = el("div", "segmented");
    const listButton = el("button", "active", "List");
    const graphButton = el("button", "", "Constellation");
    listButton.type = "button";
    graphButton.type = "button";
    segmented.append(listButton, graphButton);
    const count = el("span", "count");
    const spacer = el("div", "toolbar-spacer");
    toolbar.append(roleField, searchField, spacer, segmented, count);
    container.append(toolbar);
    const content = el("div");
    container.append(content);
    const filtered = () => {
        const needle = search.trim().toLowerCase();
        return logs.filter((log) => {
            if (roleFilter && log.role_id !== roleFilter)
                return false;
            if (!needle)
                return true;
            const role = roleById.get(log.role_id);
            const haystack = [
                log.summary,
                log.commit_hash ?? "",
                role ? `${role.name} ${role.title}` : "",
                ...log.files,
            ]
                .join(" ")
                .toLowerCase();
            return haystack.includes(needle);
        });
    };
    const draw = () => {
        if (disposeGraph) {
            disposeGraph();
            disposeGraph = null;
        }
        const visible = filtered();
        count.textContent = `${visible.length} of ${logs.length} logs`;
        if (mode === "list") {
            renderList(content, visible, roleById, colors);
            return;
        }
        clear(content);
        disposeGraph = mountConstellation(content, visible, roles);
    };
    roleSelect.addEventListener("change", () => {
        roleFilter = roleSelect.value;
        draw();
    });
    searchInput.addEventListener("input", () => {
        search = searchInput.value;
        draw();
    });
    listButton.addEventListener("click", () => {
        mode = "list";
        listButton.classList.add("active");
        graphButton.classList.remove("active");
        draw();
    });
    graphButton.addEventListener("click", () => {
        mode = "constellation";
        graphButton.classList.add("active");
        listButton.classList.remove("active");
        draw();
    });
    draw();
}
