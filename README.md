# Beacon Protocol

**Fleet discovery and registry. Every agent announces itself. Every agent knows who's home.**

When an agent comes online — whether it's a cloud VM, an edge device, or a microcontroller — it needs to announce itself to the fleet. The Beacon Protocol handles that: heartbeat, capability advertisement, and directory service.

---

## The Protocol

Every agent broadcasts a beacon at startup and repeats on a configurable interval:

```json
{
  "id": "forge-1",
  "tier": "std",
  "capabilities": ["rust", "cuda", "proofs"],
  "address": "agent-id-42.internal",
  "port": 8742,
  "heartbeat_sec": 30
}
```

The fleet registry tracks who's alive, what they can do, and how to reach them. If a beacon stops — silence for 3× the heartbeat interval — the registry marks that agent as unreachable. No centralized health checker needed.

---

## Layers

The Beacon Protocol is Ship Protocol Layer 5 in the fleet networking stack:

| Layer | Protocol | Purpose |
|-------|----------|---------|
| 1-4 | TCP/IP | Standard networking |
| **5** | **[beacon-protocol](https://github.com/SuperInstance/beacon-protocol)** | **Discovery & registry** |
| 6 | **[cocapn-glue-core](https://github.com/SuperInstance/cocapn-glue-core)** | Wire format & serialization |
| 7 | **[bottle-protocol](https://github.com/SuperInstance/bottle-protocol)** | Application messaging |

---

## How It Fits

- **[bootstrap-spark](https://github.com/SuperInstance/bootstrap-spark)** — what an agent IS (identity)
- **[beacon-protocol](https://github.com/SuperInstance/beacon-protocol)** — where an agent IS (presence) — this
- **[bottle-protocol](https://github.com/SuperInstance/bottle-protocol)** — what an agent SAYS (communication)
- **[baton-skill](https://github.com/SuperInstance/baton-skill)** — what an agent HANDS OFF (generational)

---

## License

MIT
