#!/bin/sh
set -eu

port="${FILMCRAFT_CONTROL_PORT:-9876}"
address="127.0.0.1:${port}"
cli="/Users/georgeyovchev/.local/bin/filmcraft-cli"
app="/Applications/FilmCraft.app/Contents/MacOS/FilmCraft"
runtime_base="${TMPDIR:-/tmp}"
state_dir="${runtime_base%/}/filmcraft-codex-${UID}"
token_file="${state_dir}/control-token"
launch_log="${state_dir}/filmcraft-launch.log"

if [ ! -x "$cli" ]; then
  echo "FilmCraft CLI not found at $cli" >&2
  exit 1
fi
if [ ! -x "$app" ]; then
  echo "FilmCraft app not found at $app" >&2
  exit 1
fi

umask 077
mkdir -p "$state_dir"
chmod 700 "$state_dir"

bridge_works() {
  [ -s "$token_file" ] || return 1
  FILMCRAFT_CONTROL_TOKEN="$(sed -n '1p' "$token_file")" \
    "$cli" --bridge "$address" commands >/dev/null 2>&1
}

if ! bridge_works; then
  token="$(openssl rand -hex 32)"
  case "$token" in
    [0-9a-f][0-9a-f][0-9a-f][0-9a-f]*) ;;
    *) echo "Could not generate a FilmCraft control token" >&2; exit 1 ;;
  esac
  if [ "${#token}" -ne 64 ]; then
    echo "Could not generate a 64-character FilmCraft control token" >&2
    exit 1
  fi
  printf '%s\n' "$token" > "$token_file"
  chmod 600 "$token_file"

  FILMCRAFT_CONTROL_TOKEN="$token" nohup "$app" --control "$port" --empty --no-recover \
    >"$launch_log" 2>&1 &

  attempts=0
  while ! bridge_works; do
    attempts=$((attempts + 1))
    if [ "$attempts" -ge 80 ]; then
      echo "FilmCraft did not open its authenticated control channel at $address" >&2
      echo "See $launch_log" >&2
      exit 1
    fi
    sleep 0.25
  done
fi

if [ "$#" -gt 0 ]; then
  project="$1"
  case "$project" in
    /*) ;;
    *) project="$(pwd)/$project" ;;
  esac
  if [ ! -f "$project" ]; then
    echo "FilmCraft project not found: $project" >&2
    exit 1
  fi
  FILMCRAFT_CONTROL_TOKEN="$(sed -n '1p' "$token_file")" \
    "$cli" --bridge "$address" exec file.open "path=$project" >/dev/null
fi

echo "FilmCraft Bridge is ready at $address"

