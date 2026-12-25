#!/bin/bash
set -eu
cd "$(dirname "$0")"
url=http://127.0.0.1:8765
ready() {
  [ "$(curl --noproxy '*' -fs --max-time 1 "$url/ready")" = hearing-sv ]
}
if ready; then
  open "$url/"
  exit
fi
if [ ! -f speech.dylib ] || [ speech.cpp -nt speech.dylib ] || [ ! -f kb-small.bin ] || [ ! -f silero.bin ]; then
  bash build.sh
fi
echo "Startar Direkttext …"
python=/opt/homebrew/bin/python3.12
[ -x "$python" ] || python=python3
"$python" server.py 2>engine.log &
pid=$!
trap 'kill "$pid" 2>/dev/null || true' EXIT
trap 'exit' INT TERM
until ready; do
  kill -0 "$pid" 2>/dev/null || { tail engine.log; exit 1; }
  sleep .3
done
echo "Låt fönstret vara öppet. Avsluta med Ctrl+C."
open "$url/"
wait "$pid"
