const PALETTE = [
  "#7aa2f7",
  "#bb9af7",
  "#7dcfff",
  "#9ece6a",
  "#e0af68",
  "#f7768e",
  "#ff9e64",
  "#2ac3de",
  "#c0caf5",
  "#a9b1d6",
  "#73daca",
  "#ffc777",
];

function charSum(key: string): number {
  let sum = 0;
  for (let i = 0; i < key.length; i += 1) {
    sum = (sum + key.charCodeAt(i) * (i + 3)) % 100003;
  }
  return sum;
}

export function paletteColor(key: string): string {
  return PALETTE[charSum(key) % PALETTE.length];
}

export function roleColorMap(ids: string[]): Map<string, string> {
  const map = new Map<string, string>();
  [...ids].sort().forEach((id, index) => {
    map.set(id, PALETTE[index % PALETTE.length]);
  });
  return map;
}

export function withAlpha(hex: string, alpha: number): string {
  const value = Math.round(Math.max(0, Math.min(1, alpha)) * 255)
    .toString(16)
    .padStart(2, "0");
  return `${hex}${value}`;
}
