export function el(tag, className, text) {
    const node = document.createElement(tag);
    if (className)
        node.className = className;
    if (text !== undefined)
        node.textContent = text;
    return node;
}
export function clear(node) {
    node.replaceChildren();
}
export function short(text, limit) {
    if (text.length <= limit)
        return text;
    return `${text.slice(0, Math.max(0, limit - 1))}…`;
}
export function formatDate(value) {
    if (!value)
        return "—";
    const parsed = new Date(value);
    if (Number.isNaN(parsed.getTime()))
        return value;
    return parsed.toLocaleDateString("en-CA");
}
export function formatTimestamp(value) {
    if (!value)
        return "—";
    const parsed = new Date(value);
    if (Number.isNaN(parsed.getTime()))
        return value;
    return parsed.toLocaleString();
}
let bannerTimer;
export function showBanner(message) {
    const banner = document.getElementById("banner");
    if (!banner)
        return;
    banner.textContent = message;
    banner.hidden = false;
    window.clearTimeout(bannerTimer);
    bannerTimer = window.setTimeout(() => {
        banner.hidden = true;
    }, 8000);
}
export function hideBanner() {
    const banner = document.getElementById("banner");
    if (banner)
        banner.hidden = true;
}
let tooltipTimer;
export function showTooltip(html, x, y) {
    const tooltip = document.getElementById("tooltip");
    if (!tooltip)
        return;
    tooltip.replaceChildren(html);
    tooltip.hidden = false;
    const pad = 16;
    const rect = tooltip.getBoundingClientRect();
    const left = Math.min(window.innerWidth - rect.width - pad, x + pad);
    const top = Math.min(window.innerHeight - rect.height - pad, y + pad);
    tooltip.style.left = `${Math.max(pad, left)}px`;
    tooltip.style.top = `${Math.max(pad, top)}px`;
    window.clearTimeout(tooltipTimer);
}
export function hideTooltip() {
    const tooltip = document.getElementById("tooltip");
    if (tooltip)
        tooltip.hidden = true;
    window.clearTimeout(tooltipTimer);
}
export function tipRow(label, value) {
    const row = el("div", "tip-row");
    row.textContent = `${label}: ${value}`;
    return row;
}
