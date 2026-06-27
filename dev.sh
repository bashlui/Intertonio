#!/usr/bin/env bash
# Starts everything: the three mock Provider APIs, the proxy, and the frontend.
# Ctrl-C stops them all.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
pids=()
names=()

# --- Pre-flight: ensure required tools are installed ---
missing=()
command -v uv  >/dev/null 2>&1 || missing+=("uv  — install from https://docs.astral.sh/uv/")
command -v bun >/dev/null 2>&1 || missing+=("bun — install from https://bun.sh/")

if [ ${#missing[@]} -gt 0 ]; then
  echo "ERROR: Required tools not found:" >&2
  for tool in "${missing[@]}"; do
    echo "  • $tool" >&2
  done
  exit 1
fi

# --- Pre-flight: ensure .env exists ---
if [ ! -f "$ROOT/.env" ]; then
  echo "WARNING: .env not found — copying from .env.example" >&2
  if [ -f "$ROOT/.env.example" ]; then
    cp "$ROOT/.env.example" "$ROOT/.env"
  else
    echo "ERROR: Neither .env nor .env.example found. Provider credentials will be missing." >&2
    exit 1
  fi
fi

cleanup() {
  echo
  echo "Shutting down..."
  local i
  for i in "${!pids[@]}"; do
    if kill -0 "${pids[$i]}" 2>/dev/null; then
      echo "  Stopping ${names[$i]} (PID ${pids[$i]})..."
      kill "${pids[$i]}" 2>/dev/null || true
    fi
  done
  wait 2>/dev/null || true
  echo "All processes stopped."
}
trap cleanup EXIT INT TERM

# Load credentials from .env.
set -a; . "$ROOT/.env"; set +a

start_service() {
  local name="$1"; shift
  "$@" &
  local pid=$!
  pids+=("$pid")
  names+=("$name")

  # Give the process a moment to fail on startup (e.g. missing deps, port conflict).
  sleep 0.3
  if ! kill -0 "$pid" 2>/dev/null; then
    echo "ERROR: $name (PID $pid) exited immediately. Check output above." >&2
    exit 1
  fi
}

echo "Starting mock Providers (9001 / 9002 / 9003)..."
start_service "Provider A (Atlas)"   bash -c "cd '$ROOT' && uv --project '$ROOT/mock_apis' run uvicorn mock_apis.provider_a:app --port 9001 --reload"
start_service "Provider B (Beacon)"  bash -c "cd '$ROOT' && uv --project '$ROOT/mock_apis' run uvicorn mock_apis.provider_b:app --port 9002 --reload"
start_service "Provider C (Cobalt)"  bash -c "cd '$ROOT' && uv --project '$ROOT/mock_apis' run uvicorn mock_apis.provider_c:app --port 9003 --reload"

echo "Starting proxy (8000)..."
start_service "Proxy (BFF)" bash -c "cd '$ROOT/proxy' && uv run uvicorn main:app --port 8000 --reload"

echo "Starting frontend (3000)..."
start_service "Frontend" bash -c "cd '$ROOT/frontend' && bun --bun run dev"

echo
echo "  Frontend : http://localhost:3000"
echo "  Proxy    : http://localhost:8000/docs"
echo "  Atlas    : http://localhost:9001/docs"
echo "  Beacon   : http://localhost:9002/docs"
echo "  Cobalt   : http://localhost:9003/docs"
echo
wait
