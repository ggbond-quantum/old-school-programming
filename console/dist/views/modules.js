import { api, errorMessage } from "../api.js";
import { clear, el, hideTooltip, showBanner, showTooltip, tipRow, formatTimestamp } from "../dom.js";
import { applyViewport, drawArrow, fitCanvas, resetViewport, shortModuleName, toWorld, zoomAt, } from "../canvas.js";
import { buildModuleLayout } from "../module-layout.js";
import { paletteColor, withAlpha } from "../palette.js";
function mountModuleGraph(container, data) {
    const panel = el("div", "canvas-panel");
    const canvas = el("canvas");
    const overlay = el("div", "canvas-overlay");
    const legend = el("div", "legend");
    const hullMark = el("span", "legend-swatch");
    hullMark.style.background = "#7aa2f7";
    legend.append((() => {
        const item = el("span");
        item.append(hullMark, document.createTextNode("community hull"));
        return item;
    })(), (() => {
        const item = el("span");
        const line = el("span", "legend-line");
        line.style.background = "#7aa2f7";
        item.append(line, document.createTextNode("imports"));
        return item;
    })(), (() => {
        const item = el("span");
        const line = el("span", "legend-line");
        line.style.background = "#e0af68";
        item.append(line, document.createTextNode("highlighted reference"));
        return item;
    })());
    overlay.append(legend);
    panel.append(canvas, overlay);
    panel.append(el("div", "canvas-hint", "drag to pan · wheel to zoom · hover a module · click to pin edges"));
    container.append(panel);
    let viewport = resetViewport();
    let width = 0;
    let height = 0;
    let ctx = null;
    let layoutData = null;
    let hovered = null;
    let focused = null;
    let search = "";
    const nodeByModule = new Map();
    const edgeList = data.edges;
    const matches = (module) => {
        if (!search.trim())
            return true;
        return module.toLowerCase().includes(search.trim().toLowerCase());
    };
    const neighbours = (point) => {
        const ids = new Set([point.module.module]);
        for (const edge of edgeList) {
            if (edge.source === point.module.module)
                ids.add(edge.target);
            if (edge.target === point.module.module)
                ids.add(edge.source);
        }
        return ids;
    };
    const drawHulls = (hulls) => {
        if (!ctx)
            return;
        for (const hull of hulls) {
            const color = paletteColor(`community:${hull.id}`);
            ctx.beginPath();
            ctx.arc(hull.x, hull.y, hull.radius, 0, Math.PI * 2);
            ctx.fillStyle = withAlpha(color, 0.05);
            ctx.fill();
            ctx.strokeStyle = withAlpha(color, 0.28);
            ctx.lineWidth = 1;
            ctx.stroke();
            ctx.fillStyle = withAlpha(color, 0.75);
            ctx.font = "600 10px 'Segoe UI', system-ui, sans-serif";
            ctx.textAlign = "center";
            ctx.textBaseline = "bottom";
            ctx.fillText(hull.label, hull.x, hull.y - hull.radius + 2);
        }
    };
    const drawEdges = () => {
        if (!ctx || !layoutData)
            return;
        const activeIds = focused
            ? new Set([
                focused.module.module,
                ...[...neighbours(focused)].filter((id) => id !== focused?.module.module),
            ])
            : null;
        for (const edge of edgeList) {
            const source = nodeByModule.get(edge.source);
            const target = nodeByModule.get(edge.target);
            if (!source || !target)
                continue;
            const active = activeIds
                ? activeIds.has(source.module.module) && activeIds.has(target.module.module)
                : false;
            const dim = search.trim() && !(matches(source.module.module) && matches(target.module.module));
            const color = active ? "#e0af68" : "#7aa2f7";
            const alpha = active ? 0.85 : dim ? 0.04 : 0.2;
            const mx = (source.x + target.x) / 2;
            const my = (source.y + target.y) / 2;
            const dx = target.x - source.x;
            const dy = target.y - source.y;
            const length = Math.hypot(dx, dy) || 1;
            const bend = 10;
            const cx = mx - (dy / length) * bend;
            const cy = my + (dx / length) * bend;
            ctx.strokeStyle = withAlpha(color, alpha);
            ctx.lineWidth = active ? 1.6 : 1;
            ctx.beginPath();
            ctx.moveTo(source.x, source.y);
            ctx.quadraticCurveTo(cx, cy, target.x, target.y);
            ctx.stroke();
            ctx.fillStyle = withAlpha(color, alpha);
            drawArrow(ctx, cx, cy, target.x, target.y, active ? 8 : 5);
        }
    };
    const drawNodes = () => {
        if (!ctx || !layoutData)
            return;
        const focusIds = focused ? neighbours(focused) : null;
        for (const point of layoutData.nodes) {
            const module = point.module;
            const color = paletteColor(`community:${module.community ?? "isolated"}`);
            const isMatch = matches(module.module);
            const isFocus = focusIds ? focusIds.has(module.module) : true;
            const alpha = isMatch ? (isFocus ? 1 : 0.18) : 0.08;
            ctx.globalAlpha = alpha;
            ctx.beginPath();
            ctx.arc(point.x, point.y, point.radius, 0, Math.PI * 2);
            ctx.fillStyle = color;
            ctx.shadowColor = color;
            ctx.shadowBlur = module.degree >= 4 ? 14 : 0;
            ctx.fill();
            ctx.shadowBlur = 0;
            ctx.strokeStyle = "#0a0f1e";
            ctx.lineWidth = 1.2;
            ctx.stroke();
        }
        const boxes = [];
        const ordered = [...layoutData.nodes].sort((a, b) => b.module.degree - a.module.degree);
        for (const point of ordered) {
            const module = point.module;
            if (viewport.scale <= 0.5 && module.degree < 4)
                continue;
            if (!matches(module.module))
                continue;
            if (focusIds && !focusIds.has(module.module))
                continue;
            const fontSize = module.degree >= 4 ? 10.5 : 9.5;
            const text = shortModuleName(module.module);
            ctx.font = module.degree >= 4
                ? `600 ${fontSize}px 'Segoe UI', system-ui, sans-serif`
                : `${fontSize}px 'Segoe UI', system-ui, sans-serif`;
            const textWidth = ctx.measureText(text).width;
            const top = point.y + point.radius + 4;
            const box = {
                x1: point.x - textWidth / 2 - 5,
                y1: top - 2,
                x2: point.x + textWidth / 2 + 5,
                y2: top + fontSize + 3,
            };
            if (box.x1 < 4 || box.x2 > width - 4 || box.y1 < 4 || box.y2 > height - 4)
                continue;
            const overlaps = boxes.some((other) => !(box.x2 < other.x1 || box.x1 > other.x2 || box.y2 < other.y1 || box.y1 > other.y2));
            if (overlaps)
                continue;
            boxes.push(box);
            ctx.fillStyle = "#c9d4ee";
            ctx.globalAlpha = 0.9;
            ctx.textAlign = "center";
            ctx.textBaseline = "top";
            ctx.fillText(text, point.x, top);
            if (module.degree >= 3 && module.purpose) {
                const purpose = module.purpose.length > 46 ? `${module.purpose.slice(0, 45)}…` : module.purpose;
                ctx.font = "8.5px 'Segoe UI', system-ui, sans-serif";
                const purposeWidth = ctx.measureText(purpose).width;
                const purposeTop = top + fontSize + 2;
                const purposeBox = {
                    x1: point.x - purposeWidth / 2 - 2,
                    y1: purposeTop - 1,
                    x2: point.x + purposeWidth / 2 + 2,
                    y2: purposeTop + 10,
                };
                const purposeOverlaps = boxes.some((other) => !(purposeBox.x2 < other.x1 ||
                    purposeBox.x1 > other.x2 ||
                    purposeBox.y2 < other.y1 ||
                    purposeBox.y1 > other.y2));
                if (!purposeOverlaps &&
                    purposeBox.x1 > 4 &&
                    purposeBox.x2 < width - 4 &&
                    purposeBox.y2 < height - 4) {
                    ctx.fillStyle = "#8b98bd";
                    ctx.fillText(purpose, point.x, purposeTop);
                    boxes.push(purposeBox);
                }
            }
        }
        ctx.globalAlpha = 1;
    };
    const draw = () => {
        if (!ctx || !layoutData)
            return;
        ctx.clearRect(0, 0, width, height);
        ctx.save();
        applyViewport(ctx, viewport);
        drawHulls(layoutData.hulls);
        drawEdges();
        drawNodes();
        ctx.restore();
    };
    const layout = () => {
        const fitted = fitCanvas(canvas);
        ctx = fitted.ctx;
        width = fitted.width;
        height = fitted.height;
        layoutData = buildModuleLayout(data.modules, width, height);
        nodeByModule.clear();
        layoutData.nodes.forEach((point) => nodeByModule.set(point.module.module, point));
        if (focused)
            focused = nodeByModule.get(focused.module.module) ?? null;
        draw();
    };
    const pick = (clientX, clientY) => {
        if (!layoutData)
            return null;
        const rect = canvas.getBoundingClientRect();
        const world = toWorld(viewport, clientX - rect.left, clientY - rect.top);
        let best = null;
        let bestDistance = Infinity;
        for (const point of layoutData.nodes) {
            const distance = Math.hypot(point.x - world.x, point.y - world.y);
            const reach = point.radius + 6;
            if (distance <= reach && distance < bestDistance) {
                best = point;
                bestDistance = distance;
            }
        }
        return best;
    };
    const showModule = (point, x, y) => {
        const module = point.module;
        const tip = el("div");
        tip.append(el("h4", "", module.module));
        if (module.purpose)
            tip.append(tipRow("Purpose", module.purpose));
        tip.append(tipRow("Path", module.path), tipRow("Community", module.community === null ? "isolated" : String(module.community)), tipRow("Degree", String(module.degree)), tipRow("PageRank", module.rank.toFixed(4)));
        showTooltip(tip, x, y);
    };
    let dragging = false;
    let moved = false;
    let movement = 0;
    let lastX = 0;
    let lastY = 0;
    const onPointerDown = (event) => {
        dragging = true;
        moved = false;
        movement = 0;
        lastX = event.clientX;
        lastY = event.clientY;
        canvas.setPointerCapture(event.pointerId);
        canvas.classList.add("dragging");
        hideTooltip();
    };
    const onPointerMove = (event) => {
        if (dragging) {
            const dx = event.clientX - lastX;
            const dy = event.clientY - lastY;
            movement += Math.abs(dx) + Math.abs(dy);
            if (movement > 1)
                moved = true;
            viewport = { ...viewport, tx: viewport.tx + dx, ty: viewport.ty + dy };
            lastX = event.clientX;
            lastY = event.clientY;
            draw();
            return;
        }
        const point = pick(event.clientX, event.clientY);
        if (point !== hovered) {
            hovered = point;
            draw();
        }
        if (point)
            showModule(point, event.clientX, event.clientY);
        else
            hideTooltip();
    };
    const onPointerUp = (event) => {
        canvas.releasePointerCapture(event.pointerId);
        canvas.classList.remove("dragging");
        dragging = false;
        if (!moved) {
            const point = pick(event.clientX, event.clientY);
            focused = point && point.module.module === focused?.module.module ? null : point;
            draw();
        }
    };
    const onPointerCancel = (event) => {
        if (canvas.hasPointerCapture(event.pointerId)) {
            canvas.releasePointerCapture(event.pointerId);
        }
        canvas.classList.remove("dragging");
        dragging = false;
    };
    const onPointerLeave = () => {
        hovered = null;
        hideTooltip();
        draw();
    };
    const onWheel = (event) => {
        event.preventDefault();
        const rect = canvas.getBoundingClientRect();
        const factor = event.deltaY < 0 ? 1.12 : 0.89;
        viewport = zoomAt(viewport, factor, event.clientX - rect.left, event.clientY - rect.top);
        draw();
    };
    const onDoubleClick = () => {
        viewport = resetViewport();
        focused = null;
        draw();
    };
    canvas.addEventListener("pointerdown", onPointerDown);
    canvas.addEventListener("pointermove", onPointerMove);
    canvas.addEventListener("pointerup", onPointerUp);
    canvas.addEventListener("pointercancel", onPointerCancel);
    canvas.addEventListener("lostpointercapture", onPointerCancel);
    canvas.addEventListener("pointerleave", onPointerLeave);
    canvas.addEventListener("wheel", onWheel, { passive: false });
    canvas.addEventListener("dblclick", onDoubleClick);
    let resizeTimer;
    const observer = new ResizeObserver(() => {
        window.clearTimeout(resizeTimer);
        resizeTimer = window.setTimeout(() => layout(), 120);
    });
    observer.observe(canvas);
    window.requestAnimationFrame(() => layout());
    return {
        setSearch(value) {
            search = value;
            draw();
        },
        dispose() {
            observer.disconnect();
            window.clearTimeout(resizeTimer);
            canvas.removeEventListener("pointerdown", onPointerDown);
            canvas.removeEventListener("pointermove", onPointerMove);
            canvas.removeEventListener("pointerup", onPointerUp);
            canvas.removeEventListener("pointercancel", onPointerCancel);
            canvas.removeEventListener("lostpointercapture", onPointerCancel);
            canvas.removeEventListener("pointerleave", onPointerLeave);
            canvas.removeEventListener("wheel", onWheel);
            canvas.removeEventListener("dblclick", onDoubleClick);
            hideTooltip();
            panel.remove();
        },
    };
}
export async function renderModules(container) {
    clear(container);
    const head = el("div", "view-head");
    const titles = el("div", "view-title");
    titles.append(el("h2", "", "Module graph"), el("p", "", "Import-level structure: communities, module purposes, and directed reference edges. Isolated modules are listed separately."));
    const refresh = el("button", "btn primary", "Refresh analysis");
    refresh.type = "button";
    head.append(titles, refresh);
    container.append(head);
    const stats = el("div", "stats");
    container.append(stats);
    const toolbar = el("div", "toolbar");
    const searchField = el("label", "field");
    searchField.append(el("span", "", "Search"));
    const searchInput = el("input");
    searchInput.type = "search";
    searchInput.placeholder = "module or path…";
    searchField.append(searchInput);
    const count = el("span", "count");
    toolbar.append(searchField, el("div", "toolbar-spacer"), count);
    container.append(toolbar);
    const content = el("div");
    container.append(content);
    let mounted = null;
    const renderStats = (data) => {
        clear(stats);
        const snapshot = data.snapshot;
        if (!snapshot)
            return;
        const items = [
            [String(snapshot.node_count), "modules"],
            [String(snapshot.edge_count), "edges"],
            [String(snapshot.isolated_count), "isolated"],
            [formatTimestamp(snapshot.generated_at), "generated"],
        ];
        for (const [value, label] of items) {
            const stat = el("div", "stat");
            stat.append(el("b", "", value), el("span", "", label));
            stats.append(stat);
        }
        count.textContent = snapshot.receipt;
    };
    const renderEmpty = () => {
        clear(content);
        count.textContent = "no snapshot";
        const empty = el("div", "empty");
        empty.append(el("h3", "", "No module snapshot yet"), el("p", "", "Run the import analysis to store the first snapshot."));
        const actions = el("div", "empty-actions");
        const run = el("button", "btn primary", "Run analysis");
        run.type = "button";
        run.addEventListener("click", () => void load(true));
        actions.append(run);
        empty.append(actions);
        content.append(empty);
    };
    const renderGraph = (data) => {
        clear(content);
        const side = el("div", "module-side");
        const host = el("div");
        const panel = el("aside", "isolated-panel");
        const hubs = data.modules
            .filter((module) => module.isolated === 0)
            .sort((a, b) => b.rank - a.rank)
            .slice(0, 6);
        panel.append(el("h3", "", "Connected hubs"));
        if (hubs.length === 0) {
            panel.append(el("p", "faint", "No connected modules in this snapshot."));
        }
        else {
            for (const module of hubs) {
                const item = el("div", "isolated-item");
                item.append(el("div", "mono", module.module));
                if (module.purpose)
                    item.append(el("div", "faint", module.purpose));
                panel.append(item);
            }
        }
        panel.append(el("h3", "section-gap", `Isolated modules (${data.modules.filter((module) => module.isolated !== 0).length})`));
        const isolatedModules = data.modules.filter((module) => module.isolated !== 0);
        if (isolatedModules.length === 0) {
            panel.append(el("p", "faint", "Every module has at least one import edge."));
        }
        else {
            for (const module of isolatedModules) {
                const item = el("div", "isolated-item");
                item.append(el("div", "mono", module.module));
                if (module.purpose)
                    item.append(el("div", "faint", module.purpose));
                panel.append(item);
            }
        }
        side.append(host, panel);
        content.append(side);
        mounted?.dispose();
        mounted = mountModuleGraph(host, data);
        mounted.setSearch(searchInput.value);
    };
    const load = async (refreshFirst = false) => {
        mounted?.dispose();
        mounted = null;
        refresh.disabled = true;
        try {
            const data = refreshFirst ? await api.refreshModules() : await api.modules();
            renderStats(data);
            if (!data.snapshot) {
                renderEmpty();
            }
            else {
                renderGraph(data);
            }
        }
        catch (error) {
            showBanner(`Module analysis failed: ${errorMessage(error)}`);
            count.textContent = "unavailable";
        }
        finally {
            refresh.disabled = false;
        }
    };
    refresh.addEventListener("click", () => void load(true));
    searchInput.addEventListener("input", () => mounted?.setSearch(searchInput.value));
    await load(false);
}
