import { api, errorMessage } from "../api.js";
import { clear, el, formatDate, showBanner } from "../dom.js";
import { roleColorMap } from "../palette.js";
function detailBlock(title, body) {
    const block = el("div", "detail-block");
    block.append(el("h4", "", title), el("p", "", body));
    return block;
}
function renderDetail(detail, bundle, color) {
    const profile = bundle.profile;
    clear(detail);
    detail.className = "role-detail";
    const head = el("div", "detail-head");
    const icon = el("div", "role-icon", profile.icon);
    icon.style.borderColor = color;
    const titles = el("div");
    titles.append(el("h3", "", `${profile.name} — ${profile.title}`), el("div", "detail-sub mono", profile.id));
    head.append(icon, titles);
    detail.append(head);
    detail.append(detailBlock("Role", profile.role));
    detail.append(detailBlock("Identity", profile.identity));
    detail.append(detailBlock("Communication style", profile.communication_style));
    const principles = el("div", "detail-block");
    principles.append(el("h4", "", "Principles"));
    const pills = el("div", "pills");
    profile.principles.forEach((principle) => pills.append(el("span", "pill", principle)));
    principles.append(pills);
    detail.append(principles);
    const activationRows = [
        ["prepend", profile.activation.prepend],
        ["append", profile.activation.append],
        ["persistent facts", profile.activation.persistent_facts],
    ];
    const activation = el("div", "detail-block");
    activation.append(el("h4", "", "Activation"));
    for (const [label, entries] of activationRows) {
        activation.append(el("p", "muted", `${label}: ${entries.length ? entries.join(" · ") : "none"}`));
    }
    detail.append(activation);
    const menu = el("div", "detail-block");
    menu.append(el("h4", "", "Menu"));
    const table = el("table", "menu-table");
    const header = el("tr");
    ["Code", "Description", "Action"].forEach((label) => header.append(el("th", "", label)));
    table.append(header);
    profile.menu.forEach((item) => {
        const row = el("tr");
        const code = el("td");
        code.append(el("span", "menu-code", item.code));
        const action = item.skill
            ? `skill:${item.skill}`
            : item.capability
                ? `capability:${item.capability}`
                : "prompt";
        row.append(code, el("td", "", item.description), el("td", "mono faint", action));
        if (item.prompt)
            row.title = item.prompt;
        table.append(row);
    });
    menu.append(table);
    detail.append(menu);
    const logs = el("div", "detail-block");
    logs.append(el("h4", "", "Recent work logs"));
    if (bundle.worklogs.length === 0) {
        logs.append(el("p", "faint", "No work logs recorded yet."));
    }
    else {
        for (const log of bundle.worklogs) {
            const row = el("div", "detail-log");
            row.append(el("div", "date", `${log.date}${log.commit_hash ? ` · ${log.commit_hash.slice(0, 8)}` : ""}`), el("div", "summary", log.summary));
            if (log.files.length) {
                const files = el("div", "file-chips");
                log.files.slice(0, 4).forEach((file) => files.append(el("span", "file-chip", file)));
                row.append(files);
            }
            logs.append(row);
        }
    }
    detail.append(logs);
    const adrs = el("div", "detail-block");
    adrs.append(el("h4", "", "Recent ADRs"));
    if (bundle.adrs.length === 0) {
        adrs.append(el("p", "faint", "No ADRs recorded yet."));
    }
    else {
        for (const adr of bundle.adrs) {
            adrs.append(el("div", "detail-log", `${adr.title} · ${adr.name}`));
        }
    }
    detail.append(adrs);
    if (bundle.skill_md) {
        const raw = el("details", "raw");
        raw.append(el("summary", "", "SKILL.md (excerpt)"));
        raw.append(el("pre", "raw-text", bundle.skill_md.slice(0, 2200)));
        detail.append(raw);
    }
    if (bundle.context_excerpt) {
        const context = el("details", "raw");
        context.append(el("summary", "", "Project context (excerpt)"));
        context.append(el("pre", "raw-text", bundle.context_excerpt));
        detail.append(context);
    }
}
export async function renderRoles(container) {
    clear(container);
    const head = el("div", "view-head");
    const titles = el("div", "view-title");
    titles.append(el("h2", "", "Role profiles"), el("p", "", "Ten role packages from roles/. Select a card to read its persona, menu, recent work logs, and ADRs."));
    head.append(titles);
    container.append(head);
    const layout = el("div", "roles-layout");
    const grid = el("div", "role-grid");
    const detail = el("div", "role-detail empty", "Select a role to inspect its activation bundle.");
    layout.append(grid, detail);
    container.append(layout);
    let roles;
    try {
        roles = await api.roles();
    }
    catch (error) {
        showBanner(`Could not load roles: ${errorMessage(error)}`);
        detail.textContent = "The role server did not answer. Start it with `node scripts/roleloader.mjs serve`.";
        return;
    }
    const colors = roleColorMap(roles.map((role) => role.id));
    let activationToken = 0;
    const selectRole = async (role) => {
        const token = ++activationToken;
        grid.querySelectorAll(".role-card").forEach((card) => card.classList.remove("active"));
        const active = grid.querySelector(`[data-role="${role.id}"]`);
        if (active)
            active.classList.add("active");
        clear(detail);
        detail.className = "role-detail empty";
        detail.textContent = `Loading ${role.name}…`;
        try {
            const bundle = await api.activation(role.id);
            if (token !== activationToken)
                return;
            renderDetail(detail, bundle, colors.get(role.id) ?? "#7aa2f7");
        }
        catch (error) {
            if (token !== activationToken)
                return;
            detail.className = "role-detail empty";
            detail.textContent = `Activation bundle unavailable: ${errorMessage(error)}`;
        }
    };
    for (const role of roles) {
        const card = el("button", "role-card");
        card.type = "button";
        card.dataset.role = role.id;
        card.style.setProperty("--role-color", colors.get(role.id) ?? "#7aa2f7");
        const cardHead = el("div", "role-card-head");
        cardHead.append(el("div", "role-icon", role.icon));
        const names = el("div");
        names.append(el("h3", "", role.name), el("div", "role-id", role.id));
        cardHead.append(names);
        card.append(cardHead, el("p", "role-desc", role.role));
        const meta = el("div", "role-meta");
        meta.append(el("span", "", `${role.menu_count} menu items`), el("span", "", `updated ${formatDate(role.updated_at)}`));
        card.append(meta);
        card.addEventListener("click", () => void selectRole(role));
        grid.append(card);
    }
    if (roles.length > 0) {
        void selectRole(roles[0]);
    }
}
