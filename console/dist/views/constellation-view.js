import { el, hideTooltip, showTooltip, tipRow } from "../dom.js";
import { applyViewport, fitCanvas, resetViewport, toWorld, zoomAt } from "../canvas.js";
import { roleColorMap, withAlpha } from "../palette.js";
import { buildConstellation, positionNodes, simulate, } from "../graph.js";
const LINK_COLORS = {
    role: "#7aa2f7",
    file: "#e0af68",
    date: "#bb9af7",
};
function nodeRadius(node) {
    if (node.kind === "role")
        return 12 + Math.min(8, Math.sqrt(node.degree) * 1.6);
    return 4 + Math.min(9, Math.sqrt(node.degree) * 1.7);
}
function nodeFill(node, colors) {
    if (node.kind === "role")
        return colors.get(node.role_id) ?? "#7aa2f7";
    return colors.get(node.role_id) ?? "#9ece6a";
}
function legendItem(label, color, line) {
    const item = el("span");
    const mark = el("span", line ? "legend-line" : "legend-swatch");
    mark.style.background = color;
    item.append(mark, document.createTextNode(label));
    return item;
}
export function mountConstellation(container, logs, roles) {
    const panel = el("div", "canvas-panel");
    const canvas = el("canvas");
    panel.append(canvas);
    if (logs.length === 0) {
        const empty = el("div", "empty");
        empty.append(el("h3", "", "No logs in the constellation"), el("p", "", "Clear the filters or record work with a role."));
        container.append(empty);
        return () => undefined;
    }
    const graph = buildConstellation(logs, roles);
    const colors = roleColorMap(roles.map((role) => role.id));
    const overlay = el("div", "canvas-overlay");
    const legend = el("div", "legend");
    legend.append(legendItem("role hub", "#7aa2f7", false), legendItem("work log (role color)", "#9ece6a", false), legendItem("role link", LINK_COLORS.role, true), legendItem("shared file", LINK_COLORS.file, true), legendItem("same day", LINK_COLORS.date, true));
    overlay.append(legend);
    panel.append(overlay);
    panel.append(el("div", "canvas-hint", "drag to pan · wheel to zoom · click to focus · double-click to reset"));
    container.append(panel);
    let viewport = resetViewport();
    let width = 0;
    let height = 0;
    let ctx = null;
    let hovered = null;
    let focused = null;
    const neighbourIds = new Set();
    const nodeById = new Map(graph.nodes.map((node) => [node.id, node]));
    const setFocus = (node) => {
        focused = node;
        neighbourIds.clear();
        if (node) {
            neighbourIds.add(node.id);
            for (const link of graph.links) {
                if (link.source === node.id)
                    neighbourIds.add(link.target);
                if (link.target === node.id)
                    neighbourIds.add(link.source);
            }
        }
        draw();
    };
    const drawLabels = () => {
        const context = ctx;
        if (!context || viewport.scale < 0.45)
            return;
        const boxes = [];
        const ordered = [...graph.nodes].sort((a, b) => {
            if (a.kind !== b.kind)
                return a.kind === "role" ? -1 : 1;
            return b.degree - a.degree;
        });
        ordered.forEach((node, index) => {
            const dim = focused !== null && !neighbourIds.has(node.id) ? 0.22 : 1;
            if (dim < 0.5)
                return;
            const isRole = node.kind === "role";
            const fontSize = isRole ? 12 : 9.5;
            context.font = isRole
                ? `600 ${fontSize}px 'Segoe UI', system-ui, sans-serif`
                : `${fontSize}px 'Segoe UI', system-ui, sans-serif`;
            const textWidth = context.measureText(node.label).width;
            const textHeight = fontSize + 3;
            const above = !isRole && index % 2 === 0;
            const top = above
                ? node.y - nodeRadius(node) - 6 - textHeight
                : node.y + nodeRadius(node) + 5;
            const box = {
                x1: node.x - textWidth / 2 - 7,
                y1: top - 2,
                x2: node.x + textWidth / 2 + 7,
                y2: top + textHeight + 2,
            };
            if (box.x1 < 4 || box.x2 > width - 4 || box.y1 < 4 || box.y2 > height - 4)
                return;
            const overlaps = boxes.some((other) => !(box.x2 < other.x1 || box.x1 > other.x2 || box.y2 < other.y1 || box.y1 > other.y2));
            if (overlaps)
                return;
            boxes.push(box);
            context.fillStyle = isRole ? "#f2f5ff" : "#c6d2f0";
            context.globalAlpha = dim * 0.9;
            context.textAlign = "center";
            context.textBaseline = "top";
            context.fillText(node.label, node.x, top);
        });
        context.globalAlpha = 1;
    };
    const draw = () => {
        if (!ctx)
            return;
        ctx.clearRect(0, 0, width, height);
        ctx.save();
        applyViewport(ctx, viewport);
        for (const link of graph.links) {
            const source = nodeById.get(link.source);
            const target = nodeById.get(link.target);
            if (!source || !target)
                continue;
            const active = focused !== null && (link.source === focused.id || link.target === focused.id);
            const base = LINK_COLORS[link.kind];
            ctx.strokeStyle = withAlpha(base, active ? 0.9 : 0.16);
            ctx.lineWidth = active ? 1.8 : 1;
            ctx.beginPath();
            ctx.moveTo(source.x, source.y);
            ctx.lineTo(target.x, target.y);
            ctx.stroke();
        }
        for (const node of graph.nodes) {
            const radius = nodeRadius(node);
            const fill = nodeFill(node, colors);
            const dim = focused !== null && !neighbourIds.has(node.id) ? 0.22 : node === hovered ? 1 : 0.92;
            ctx.globalAlpha = dim;
            ctx.beginPath();
            ctx.arc(node.x, node.y, radius, 0, Math.PI * 2);
            ctx.fillStyle = fill;
            ctx.shadowColor = fill;
            ctx.shadowBlur = node.kind === "role" ? 18 : node.degree > 2 ? 10 : 0;
            ctx.fill();
            ctx.shadowBlur = 0;
            ctx.strokeStyle = "#0b1020";
            ctx.lineWidth = 1.5;
            ctx.stroke();
        }
        ctx.globalAlpha = 1;
        drawLabels();
        ctx.restore();
    };
    const layout = () => {
        const fitted = fitCanvas(canvas);
        ctx = fitted.ctx;
        width = fitted.width;
        height = fitted.height;
        positionNodes(graph.nodes, width, height);
        simulate(graph.nodes, graph.links, width, height);
        draw();
    };
    const showNode = (node, x, y) => {
        const tip = el("div");
        tip.append(el("h4", "", node.label));
        if (node.kind === "role") {
            tip.append(tipRow("Type", "role hub"), tipRow("Logs", String(node.degree)));
            tip.append(tipRow("Profile", node.summary));
        }
        else {
            const role = roles.find((item) => item.id === node.role_id);
            tip.append(tipRow("Role", role ? `${role.icon} ${role.name}` : node.role_id), tipRow("Date", node.date), tipRow("Summary", node.summary));
            if (node.commit_hash)
                tip.append(tipRow("Commit", node.commit_hash.slice(0, 10)));
            if (node.files.length) {
                const files = el("div", "tip-files");
                node.files.forEach((file) => files.append(el("span", "file-chip", file)));
                tip.append(files);
            }
        }
        tip.append(tipRow("Degree", String(node.degree)));
        showTooltip(tip, x, y);
    };
    const pick = (clientX, clientY) => {
        const rect = canvas.getBoundingClientRect();
        const world = toWorld(viewport, clientX - rect.left, clientY - rect.top);
        let best = null;
        let bestDistance = Infinity;
        for (const node of graph.nodes) {
            const distance = Math.hypot(node.x - world.x, node.y - world.y);
            const reach = nodeRadius(node) + 7;
            if (distance <= reach && distance < bestDistance) {
                best = node;
                bestDistance = distance;
            }
        }
        return best;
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
        const node = pick(event.clientX, event.clientY);
        if (node !== hovered) {
            hovered = node;
            draw();
        }
        if (node) {
            showNode(node, event.clientX, event.clientY);
        }
        else {
            hideTooltip();
        }
    };
    const onPointerUp = (event) => {
        canvas.releasePointerCapture(event.pointerId);
        canvas.classList.remove("dragging");
        dragging = false;
        if (!moved) {
            const node = pick(event.clientX, event.clientY);
            setFocus(node && node.id === focused?.id ? null : node);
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
        setFocus(null);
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
    return () => {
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
    };
}
