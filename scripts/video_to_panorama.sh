#!/usr/bin/env bash
# Usage: scripts/video_to_panorama.sh room.mp4 kitchen
set -euo pipefail
[ $# -eq 2 ] || { echo "usage: $0 VIDEO ROOM_NAME" >&2; exit 1; }
video=$1 room=$2
data="work/$room/data"
ns-process-data video --data "$video" --output-dir "$data"
ns-train nerfacto --data "$data" --output-dir "work/$room/runs" --viewer.quit-on-train-completion True
config=$(ls -t work/"$room"/runs/*/nerfacto/*/config.yml | head -1)
python "$(dirname "$0")/render_panorama.py" "$config" "$data" "panoramas/$room.jpg"
echo "Upload panoramas/$room.jpg to the tour builder."
