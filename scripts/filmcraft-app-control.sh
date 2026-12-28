#!/bin/sh
set -eu

port="${FILMCRAFT_CONTROL_PORT:-9876}"
runtime_base="${TMPDIR:-/tmp}"
token_file="${runtime_base%/}/filmcraft-codex-${UID}/control-token"

if [ ! -s "$token_file" ]; then
  echo "FilmCraft control token is unavailable" >&2
  exit 1
fi

export FILMCRAFT_CONTROL_TOKEN
FILMCRAFT_CONTROL_TOKEN="$(sed -n '1p' "$token_file")"
exec /Applications/FilmCraft.app/Contents/MacOS/FilmCraft --control "$port" --empty --no-recover
