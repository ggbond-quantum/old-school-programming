import { api, errorMessage } from "../api.js";
import { clear, el, formatTimestamp, showBanner, short } from "../dom.js";
export const BOARD_STATUSES = ["backlog", "doing", "blocked", "done"];
const STATUS_LABELS = {
    backlog: "Backlog",
    doing: "Doing",
    blocked: "Blocked",
    done: "Done",
};
export function groupBoardRows(rows) {
    const columns = BOARD_STATUSES.map((status) => ({ status, rows: [] }));
    for (const row of rows) {
        const column = columns.find((candidate) => candidate.status === row.status);
        if (column)
            column.rows.push(row);
    }
    return columns;
}
function refusalText(error) {
    const message = errorMessage(error).replace(/^HTTP \d{3}: /, "");
    const separator = message.indexOf(" — ");
    const body = separator >= 0 ? message.slice(separator + 3) : message;
    try {
        const parsed = JSON.parse(body);
        if (typeof parsed.detail === "string" && parsed.detail)
            return parsed.detail;
    }
    catch {
        return body;
    }
    return body;
}
function renderCard(row, status, onMove) {
    const card = el("article", "board-card");
    const head = el("div", "board-card-head");
    head.append(el("span", "mono", row.id));
    card.append(head);
    card.append(el("p", "", row.task));
    const meta = el("div", "board-meta");
    meta.append(el("span", "mono", row.spec ? short(row.spec, 48) : "—"));
    meta.append(el("span", "", formatTimestamp(row.updated)));
    if (row.note)
        meta.append(el("span", "faint", row.note));
    card.append(meta);
    const actions = el("div", "board-actions");
    for (const target of BOARD_STATUSES) {
        if (target === status)
            continue;
        const button = el("button", "", `Move to ${target}`);
        button.type = "button";
        button.addEventListener("click", () => {
            button.disabled = true;
            onMove(row.id, target);
        });
        actions.append(button);
    }
    card.append(actions);
    return card;
}
export async function renderBoard(container) {
    clear(container);
    const head = el("div", "view-head");
    const titles = el("div", "view-title");
    titles.append(el("h2", "", "Board"), el("p", "", "The task pool from .osp/kanban.md. Markdown stays canonical; a move to done is gated on its Spec's unchecked criteria."));
    head.append(titles);
    container.append(head);
    const toolbar = el("div", "toolbar");
    const form = el("form", "board-form");
    const taskField = el("label", "field");
    taskField.append(el("span", "", "Task"));
    const taskInput = el("input");
    taskInput.type = "text";
    taskInput.placeholder = "what needs doing?";
    taskField.append(taskInput);
    const specField = el("label", "field");
    specField.append(el("span", "", "Spec"));
    const specInput = el("input");
    specInput.type = "text";
    specInput.placeholder = "optional spec path";
    specField.append(specInput);
    const addButton = el("button", "btn primary", "Add");
    addButton.type = "submit";
    form.append(taskField, specField, addButton);
    const counts = el("span", "count");
    const formError = el("div", "board-error");
    formError.hidden = true;
    toolbar.append(form, el("div", "toolbar-spacer"), counts, formError);
    container.append(toolbar);
    const grid = el("div", "board-grid");
    container.append(grid);
    function showMoveError(status, message) {
        const column = grid.querySelector(`[data-status="${status}"]`);
        if (!column) {
            showBanner(message);
            return;
        }
        column.append(el("div", "board-error", message));
    }
    const moveChains = new Map();
    function move(id, target) {
        const previous = moveChains.get(id) ?? Promise.resolve();
        const next = previous.then(async () => {
            try {
                await api.moveBoardTask(id, target);
                await load();
            }
            catch (error) {
                await load();
                showMoveError(target, refusalText(error));
            }
        });
        moveChains.set(id, next);
        return next;
    }
    function renderGrid(rows) {
        clear(grid);
        for (const column of groupBoardRows(rows)) {
            const section = el("section", "board-column");
            section.dataset.status = column.status;
            const columnHead = el("div", "board-column-head");
            columnHead.append(el("span", "", STATUS_LABELS[column.status]), el("span", "count", String(column.rows.length)));
            section.append(columnHead);
            if (column.rows.length === 0) {
                section.append(el("p", "faint", "No tasks"));
            }
            for (const row of column.rows) {
                section.append(renderCard(row, column.status, (id, target) => void move(id, target)));
            }
            grid.append(section);
        }
    }
    let loadToken = 0;
    async function load() {
        const token = ++loadToken;
        let data;
        try {
            data = await api.board();
        }
        catch (error) {
            if (token !== loadToken)
                return;
            clear(grid);
            showBanner(`Could not load the board: ${errorMessage(error)}`);
            counts.textContent = "unavailable";
            const empty = el("div", "empty");
            empty.append(el("h3", "", "Board unavailable"), el("p", "", "Start the role server with `node scripts/roleloader.mjs serve`, then reload."));
            grid.append(empty);
            return;
        }
        if (token !== loadToken)
            return;
        counts.textContent = BOARD_STATUSES.map((status) => `${STATUS_LABELS[status]} ${data.counts[status] ?? 0}`).join(" · ");
        renderGrid(data.rows);
    }
    async function addTask() {
        const submittedTask = taskInput.value;
        const submittedSpec = specInput.value;
        addButton.disabled = true;
        formError.hidden = true;
        try {
            await api.addBoardTask(submittedTask.trim(), submittedSpec.trim());
            if (taskInput.value === submittedTask)
                taskInput.value = "";
            if (specInput.value === submittedSpec)
                specInput.value = "";
            await load();
        }
        catch (error) {
            formError.textContent = refusalText(error);
            formError.hidden = false;
        }
        finally {
            addButton.disabled = false;
        }
    }
    form.addEventListener("submit", (event) => {
        event.preventDefault();
        void addTask();
    });
    await load();
}
