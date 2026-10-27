export function resetViewport() {
    return { scale: 1, tx: 0, ty: 0 };
}
export function toWorld(viewport, x, y) {
    return {
        x: (x - viewport.tx) / viewport.scale,
        y: (y - viewport.ty) / viewport.scale,
    };
}
export function zoomAt(viewport, factor, x, y) {
    const scale = Math.max(0.35, Math.min(3.6, viewport.scale * factor));
    const ratio = scale / viewport.scale;
    return {
        scale,
        tx: x - (x - viewport.tx) * ratio,
        ty: y - (y - viewport.ty) * ratio,
    };
}
export function fitCanvas(canvas) {
    const rect = canvas.getBoundingClientRect();
    const width = Math.max(1, Math.round(rect.width));
    const height = Math.max(1, Math.round(rect.height));
    const ratio = window.devicePixelRatio || 1;
    canvas.width = Math.round(width * ratio);
    canvas.height = Math.round(height * ratio);
    const ctx = canvas.getContext("2d");
    if (!ctx)
        throw new Error("Canvas 2D is unavailable");
    ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
    return { ctx, width, height };
}
export function applyViewport(ctx, viewport) {
    ctx.translate(viewport.tx, viewport.ty);
    ctx.scale(viewport.scale, viewport.scale);
}
export function drawArrow(ctx, x1, y1, x2, y2, size = 6) {
    const angle = Math.atan2(y2 - y1, x2 - x1);
    ctx.beginPath();
    ctx.moveTo(x2, y2);
    ctx.lineTo(x2 - Math.cos(angle - 0.45) * size, y2 - Math.sin(angle - 0.45) * size);
    ctx.lineTo(x2 - Math.cos(angle + 0.45) * size, y2 - Math.sin(angle + 0.45) * size);
    ctx.closePath();
    ctx.fill();
}
export function shortModuleName(module) {
    const parts = module.split("/");
    return parts[parts.length - 1] ?? module;
}
