# 02 SAD impact

## SAD views touched

| SAD view | Change |
|---|---|
| 05 BB7 | Bundle |
| views/data-and-state | `.osp` schema |
| 06 Runtime | Injection, no-op |
| 07 Deployment | Install |
| 09 Decisions | ADR |

## Alternatives considered

| Rejected | Why |
|---|---|
| `npx skills` | No scripts/hooks |
| Native only | No path contract |
| Assets in skills | Breaks imports |
| Always materialize | Duplicate |
| Marketplace | Latency |
