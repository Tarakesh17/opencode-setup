# kiutils-rs Recipes

## Goal

These are the baseline patterns for offline, structural KiCad file edits with `kiutils-rs`.

## Core rule

Use typed setter/upsert/remove helpers for edits you want to write back.

Do not mutate through `ast_mut()` and then expect `write()` to succeed.

## Minimal safe mutation

```rust
use kiutils_rs::PcbFile;

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let mut doc = PcbFile::read("input.kicad_pcb")?;

    doc.set_version(20260101)
        .set_generator("ki-stack")
        .set_generator_version("dev")
        .set_title("Demo Board")
        .upsert_property("EditedBy", "agent")
        .remove_property("Obsolete");

    doc.write("output.kicad_pcb")?;
    Ok(())
}
```

## Lossless vs canonical

- `WriteMode::Lossless`: preserve unrelated formatting and tokens
- `WriteMode::Canonical`: emit normalized representation

Default to lossless unless normalization is explicitly desired.

## Inspect before writing custom code

```bash
cargo run -p kiutils_kicad --bin kiutils-inspect -- \
  path/to/file.kicad_pcb \
  --show-unknown --show-diagnostics --show-canonical
```

Useful flags:

- `--json`
- `--show-cst`
- `--show-canonical`
- `--show-unknown`
- `--show-diagnostics`

## When to use kiutils-rs

- offline file edits
- metadata updates
- library table updates
- design rules edits
- lossless structural transforms

## When not to use it

- when a live IPC edit is simpler and safer
- when the task is just rendering or checking
- when a raw text patch is not structurally meaningful
