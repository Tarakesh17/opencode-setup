#!/usr/bin/env bash
# Restore Tarakesh's OpenCode setup from this repo.
# Safe to re-run: every file it replaces is backed up next to the original
# with a .bak-<timestamp> suffix.
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CONFIG_DIR="${XDG_CONFIG_HOME:-$HOME/.config}/opencode"
SHARE_DIR="$HOME/.local/share/ki-stack/skills/ki-stack"
STAMP="$(date +%Y%m%d-%H%M%S)"

say() { printf '  %s\n' "$*"; }
backup() {
  local target="$1"
  if [ -e "$target" ] || [ -L "$target" ]; then
    cp -pR "$target" "$target.bak-$STAMP"
  fi
}

echo "==> Installing OpenCode setup into $CONFIG_DIR"
mkdir -p "$CONFIG_DIR"

# 1. Config files -------------------------------------------------------------
for f in opencode.jsonc oh-my-opencode-slim.jsonc cli.json package.json package-lock.json; do
  backup "$CONFIG_DIR/$f"
  cp "$REPO_DIR/config/$f" "$CONFIG_DIR/$f"
done
say "config: 5 files copied"

# Rewrite the two hard-coded /Users/tarakesh paths for this machine.
python3 - "$CONFIG_DIR" <<'PY'
import os, sys
cfg = sys.argv[1]
home = os.path.expanduser("~")

p = os.path.join(cfg, "cli.json")
t = open(p).read()
t = t.replace("/Users/tarakesh/.config/opencode", cfg)
open(p, "w").write(t)

p = os.path.join(cfg, "opencode.jsonc")
t = open(p).read()
t = t.replace("/Users/tarakesh/.local/bin/mcp-video", os.path.join(home, ".local/bin/mcp-video"))
open(p, "w").write(t)
PY
say "paths: cli.json plugin path + mcp-video command rewritten for this HOME"

# 2. Agents and commands ------------------------------------------------------
mkdir -p "$CONFIG_DIR/agents" "$CONFIG_DIR/commands"
for d in agents commands; do
  for f in "$REPO_DIR/config/$d"/*.md; do
    b="$(basename "$f")"
    backup "$CONFIG_DIR/$d/$b"
    cp "$f" "$CONFIG_DIR/$d/$b"
  done
done
say "agents/commands: $(ls "$REPO_DIR/config/agents" | wc -l | tr -d ' ') agents, $(ls "$REPO_DIR/config/commands" | wc -l | tr -d ' ') commands"

# 3. Local plugin --------------------------------------------------------------
mkdir -p "$CONFIG_DIR/plugins/todo-progress"
for f in "$REPO_DIR/plugins/todo-progress"/*; do
  b="$(basename "$f")"
  backup "$CONFIG_DIR/plugins/todo-progress/$b"
  cp "$f" "$CONFIG_DIR/plugins/todo-progress/$b"
done
say "plugin: todo-progress copied"

# 4. Skills — symlink every packed skill into ~/.config/opencode/skills --------
mkdir -p "$CONFIG_DIR/skills"
count=0
for d in "$REPO_DIR/skills"/*/; do
  name="$(basename "$d")"
  target="$CONFIG_DIR/skills/$name"
  if [ -e "$target" ] || [ -L "$target" ]; then
    mv "$target" "$CONFIG_DIR/skills/.$name.bak-$STAMP"
  fi
  ln -s "${d%/}" "$target"
  count=$((count + 1))
done
say "skills: $count linked into $CONFIG_DIR/skills"

# 4b. Instagram agent pack: seed the voice profile from the template ----------
mkdir -p "$CONFIG_DIR/instagram"
if [ ! -f "$CONFIG_DIR/instagram/voice.md" ]; then
  cp "$REPO_DIR/templates/voice.md" "$CONFIG_DIR/instagram/voice.md"
  say "instagram: voice template copied to $CONFIG_DIR/instagram/voice.md (fill it in)"
else
  say "instagram: $CONFIG_DIR/instagram/voice.md already exists, left untouched"
fi

# 5. Shared Ki-Stack support files (bin/, references/, templates/, examples/) --
if [ ! -d "$SHARE_DIR" ]; then
  mkdir -p "$(dirname "$SHARE_DIR")"
  cp -R "$REPO_DIR/shared/ki-stack" "$SHARE_DIR"
  say "shared: Ki-Stack support files copied to $SHARE_DIR"
else
  say "shared: $SHARE_DIR already exists, left untouched"
fi

cat <<EOF

==> Done. Manual steps on a new machine:

  1. Install tools (once):
       uv tool install mcp-video --with "cryptography<49"   # pinned: 1.6.21+ needs cryptography>=50
       brew install node gh                                  # only if missing
     OpenCode itself installs the npm/git plugins on first start.

  2. Authenticate remote MCP servers:
       opencode mcp auth hf-image     # Hugging Face OAuth -> Z-Image + dynamic_space (Wan 2.2, Qwen-Image)
       opencode mcp auth composio     # Composio app connectors (connect only the apps you need)
       opencode mcp auth vercel       # vercel-plugin MCP
       export POLLINATIONS_API_KEY=...  # enter.pollinations.ai (low budget cap); add to ~/.zshrc
       # do NOT run "polli harness opencode on": it changes the default model
     mcp-cut expects a local Kinocut cutter service on http://127.0.0.1:5656/mcp
     (remove that entry from $CONFIG_DIR/opencode.jsonc if you do not run it).

  3. Start OpenCode and check:
       opencode mcp list              # composio, context7, ffmpeg, gh_grep, hf-image, mcp-cut,
                                      # mcp-video, playwright, pollinations, vercel
     Tokens and OAuth state live outside this repo (default: no secrets committed):
       ~/.local/share/opencode/mcp-auth.json, ~/.cache/huggingface/token,
       $POLLINATIONS_API_KEY

  4. Heavy media for the two video skills is not packed; see docs/UPSTREAM.md.
EOF
