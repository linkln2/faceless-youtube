#!/bin/sh
# Headless FilmCraft control for v005: same interface as filmcraft-control.sh,
# but loads videos/v005-november-17-blackout/november-17-blackout.fcproj, runs the
# command, and saves back (only for `exec`). Use when the app's bridge is not running.
set -eu
here="$(cd "$(dirname "$0")" && pwd)"
proj="${FC_PROJECT:-$here/../videos/v005-november-17-blackout/november-17-blackout.fcproj}"
cli=/Users/georgeyovchev/.local/bin/filmcraft-cli
if [ "${1:-}" = "exec" ]; then
  exec "$cli" --project "$proj" --save "$@"
else
  exec "$cli" --project "$proj" "$@"
fi
