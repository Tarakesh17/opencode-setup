# KiCad Version Matrix

## Why this exists

KiCad automation behavior changes materially across versions. `ki-stack` skills should state the relevant assumptions instead of pretending one workflow fits every installation.

## Summary

### KiCad 9 and 10

- `kicad-python` works against the KiCad IPC API
- a running KiCad GUI instance is the normal path
- API server support must be enabled in KiCad preferences
- the older SWIG bindings still exist, but they are maintenance-mode and should not be the default recommendation

### KiCad 11+

- headless API server support exists via `kicad-cli api-server`
- `kicad-python` can use headless mode with `KiCad(headless=True, ...)`
- this makes automation easier in CI, scripts, and agent workflows without a visible GUI session

## Environment variables

Important IPC environment variables:

- `KICAD_API_SOCKET`
- `KICAD_API_TOKEN`

Plugins launched by KiCad get these automatically. External scripts may not.

## Practical guidance

- If the agent needs live state and a board is already open, prefer `kicad-python`.
- If the agent needs rendering or checks, prefer `kicad-cli`.
- If the agent is editing files offline, prefer `kiutils-rs`.
- If the IPC path fails, capture the version and fall back to CLI or file-based workflows where possible.
