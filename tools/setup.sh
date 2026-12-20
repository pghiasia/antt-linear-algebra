#!/usr/bin/env bash
# One-time setup on macOS or Linux. Safe to run again: each step is skipped if it is already done.
#
#   ./tools/setup.sh
#
# It puts two checkouts OUTSIDE this repository (default: ~/src), on purpose: the measured Claude
# sessions run inside proofloop's folder, and nothing above that folder may hold this project's
# plan or hypotheses.
#
#   ~/src/rattle      github.com/anthropics/rattle, folders antt/ and skills/ only, at the pinned commit
#   ~/src/proofloop   github.com/vpetreski/proofloop at the pinned commit
#
# Then it builds AnTT (about 10 to 15 minutes, about 9 GiB of memory by its README), copies AnTT's
# agent skill into .claude/skills/ for your own Claude Code sessions, and writes .env.
set -euo pipefail

REPO="$(cd "$(dirname "$0")/.." && pwd)"
SRC="${LA_SRC_DIR:-$HOME/src}"
say() { printf '\n== %s\n' "$*"; }
fail() { printf 'error: %s\n' "$*" >&2; exit 1; }
pin() { sed -n "s/.*\"$1\": *\"\\([^\"]*\\)\".*/\\1/p" "$REPO/pins.json"; }

RATTLE_COMMIT="$(pin rattle_commit)"
PROOFLOOP_COMMIT="$(pin proofloop_commit)"
[ -n "$RATTLE_COMMIT" ] && [ -n "$PROOFLOOP_COMMIT" ] || fail "could not read pins.json"

say "Checking what is installed"
if [ "$(uname -s)" = "Darwin" ]; then
  # On macOS, git, cc and python3 exist as stand-ins even before the tools behind them are installed.
  xcode-select -p >/dev/null 2>&1 || fail "the Xcode Command Line Tools are missing. Run: xcode-select --install"
fi
command -v git >/dev/null || fail "git is missing. On macOS: xcode-select --install"
command -v cc >/dev/null || fail "no C compiler (AnTT builds mimalloc with one). On macOS: xcode-select --install"
command -v cargo >/dev/null || fail "cargo is missing. Install rustup from https://rustup.rs, open a new terminal, run this again"
command -v rustup >/dev/null || fail "rustup is missing (AnTT pins a nightly toolchain that rustup fetches): https://rustup.rs"

PY=""
for candidate in python3.13 python3.12 python3.11 python3; do
  if command -v "$candidate" >/dev/null && "$candidate" -c 'import sys; sys.exit(sys.version_info < (3, 11))'; then
    PY="$(command -v "$candidate")"; break
  fi
done
[ -n "$PY" ] || fail "Python 3.11 or newer is needed (proofloop requires it). With Homebrew: brew install python@3.12"
echo "python: $PY ($("$PY" --version 2>&1))"

if command -v claude >/dev/null; then
  echo "claude: $(claude --version 2>/dev/null || echo found)"
else
  echo "note: the 'claude' command is not on PATH. It is needed for the model runs, not for the build."
fi

if [ "$(uname -s)" = "Darwin" ]; then
  MEM_GIB=$(( $(sysctl -n hw.memsize) / 1073741824 ))
  echo "memory: ${MEM_GIB} GiB"
  if [ "$MEM_GIB" -lt 12 ]; then
    echo "note: AnTT's README gives about 9 GiB for the build. With ${MEM_GIB} GiB, close other apps first;"
    echo "      the build may be slow. If it is killed, run it again: cargo resumes where it stopped."
  fi
fi

say "rattle (AnTT and the skills) in $SRC/rattle"
mkdir -p "$SRC"
if [ ! -d "$SRC/rattle/.git" ]; then
  git clone --depth 1 --filter=blob:none --sparse https://github.com/anthropics/rattle "$SRC/rattle"
  git -C "$SRC/rattle" sparse-checkout set antt skills
fi
[ -f "$SRC/rattle/antt/Cargo.toml" ] || fail "$SRC/rattle has no antt/ folder. If it is an old partial checkout: git -C $SRC/rattle sparse-checkout set antt skills"
HEAD="$(git -C "$SRC/rattle" rev-parse HEAD)"
if [ "$HEAD" != "$RATTLE_COMMIT" ]; then
  echo "warning: rattle is at $HEAD, not the pinned $RATTLE_COMMIT."
  echo "         Trying to fetch the pinned commit."
  git -C "$SRC/rattle" fetch --depth 1 origin "$RATTLE_COMMIT" && git -C "$SRC/rattle" checkout --quiet "$RATTLE_COMMIT" \
    || echo "         Could not. tools/preflight.py will fail on this until pins.json and the checkout agree."
fi

say "Building AnTT (the long step)"
if [ -x "$SRC/rattle/antt/target/release/antt" ] && [ -x "$SRC/rattle/antt/target/release/antt-core" ]; then
  echo "already built: $SRC/rattle/antt/target/release/antt"
else
  ( cd "$SRC/rattle/antt" && time cargo build --release -p antt -p antt-core )
fi
[ -x "$SRC/rattle/antt/target/release/antt" ] || fail "the build did not produce target/release/antt"

say "proofloop in $SRC/proofloop"
if [ ! -d "$SRC/proofloop/.git" ]; then
  git clone https://github.com/vpetreski/proofloop "$SRC/proofloop"
fi
if [ "$(git -C "$SRC/proofloop" rev-parse HEAD)" != "$PROOFLOOP_COMMIT" ]; then
  git -C "$SRC/proofloop" fetch --quiet origin || true
  git -C "$SRC/proofloop" checkout --quiet "$PROOFLOOP_COMMIT" || fail "could not check out proofloop at $PROOFLOOP_COMMIT"
fi
echo "proofloop at $(git -C "$SRC/proofloop" rev-parse --short HEAD)"

say "AnTT's agent skill for your own Claude Code sessions"
mkdir -p "$REPO/.claude/skills/antt"
cp "$SRC/rattle/skills/antt/SKILL.md" "$REPO/.claude/skills/antt/SKILL.md"
echo "copied to .claude/skills/antt/SKILL.md (Apache-2.0, from the rattle repository; not committed here)"

say "Writing .env"
cat > "$REPO/.env" <<EOF
# Written by tools/setup.sh. The tools read this file.
PROOFLOOP_ANTT_DIR=$SRC/rattle/antt
PROOFLOOP_DIR=$SRC/proofloop
LA_PYTHON=$PY
# The model for the measured runs, as Claude Code names it, and the effort and round cap.
LA_MODEL=claude-opus-5-5
LA_EFFORT=high
LA_ROUNDS=12
EOF
cat "$REPO/.env"

say "Done. Next:"
echo "  ./la preflight"
