#!/usr/bin/env bash
# extract_audio.sh
#
# Extract a short audio clip from a video file (e.g. Google Photos .mov/.mp4)
# and save it as an .mp3 ready to drop into resources/sounds/.
#
# Requirements: ffmpeg  (brew install ffmpeg)
#
# ── Usage ─────────────────────────────────────────────────────────────────────
#
#   ./scripts/extract_audio.sh <input_video> <output_name> [start] [duration]
#
#   input_video   Path to your video file (.mov, .mp4, etc.)
#   output_name   Event key name WITHOUT .mp3  (e.g. milestone_10, leech)
#                 The file will be saved to resources/sounds/<output_name>.mp3
#   start         (optional) Timestamp to start from. Default: 0
#                 Format: seconds (e.g. 3) or HH:MM:SS (e.g. 0:00:03)
#   duration      (optional) Length of the clip in seconds. Default: 3
#
# ── Examples ──────────────────────────────────────────────────────────────────
#
#   Extract first 3 seconds from a video → milestone_10.mp3
#     ./scripts/extract_audio.sh ~/Downloads/ba_meow.mov milestone_10
#
#   Extract 2 seconds starting at 0:05 → leech.mp3
#     ./scripts/extract_audio.sh ~/Downloads/chi_scream.mov leech 5 2
#
#   Extract 4 seconds starting at 0:01:30 → session_end.mp3
#     ./scripts/extract_audio.sh ~/Downloads/cats.mov session_end 1:30 4
#
# ── Google Photos workflow ────────────────────────────────────────────────────
#
#   1. Open Google Photos on your phone or photos.google.com
#   2. Find the video with the cat sound you want
#   3. Download it (phone: share → save to files; web: ⋮ → download)
#   4. Run this script on the downloaded file
#   5. Drop the generated .mp3 into resources/sounds/  (or let -o do it)
#   6. Run ./scripts/build.sh to rebuild the .ankiaddon
#
# ─────────────────────────────────────────────────────────────────────────────

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SOUNDS_DIR="$(dirname "$SCRIPT_DIR")/resources/sounds"

# ── Argument validation ───────────────────────────────────────────────────────
if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <input_video> <output_name> [start] [duration]"
  echo "Example: $0 ~/Downloads/ba_meow.mov milestone_10 0 3"
  exit 1
fi

INPUT="$1"
OUTPUT_NAME="$2"
START="${3:-0}"
DURATION="${4:-3}"
OUTPUT="$SOUNDS_DIR/${OUTPUT_NAME}.mp3"

if [[ ! -f "$INPUT" ]]; then
  echo "Error: input file not found: $INPUT"
  exit 1
fi

if ! command -v ffmpeg &>/dev/null; then
  echo "Error: ffmpeg is not installed."
  echo "Install it with:  brew install ffmpeg"
  exit 1
fi

# ── Extract ───────────────────────────────────────────────────────────────────
echo "Input:    $INPUT"
echo "Output:   $OUTPUT"
echo "Start:    ${START}s"
echo "Duration: ${DURATION}s"
echo ""

ffmpeg -y \
  -i "$INPUT" \
  -ss "$START" \
  -t "$DURATION" \
  -vn \
  -acodec libmp3lame \
  -q:a 2 \
  "$OUTPUT"

echo ""
echo "✅ Saved: $OUTPUT"
echo ""
echo "Next: rebuild the addon with  ./scripts/build.sh"
