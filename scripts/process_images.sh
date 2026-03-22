#!/usr/bin/env bash
# process_images.sh
# Converts all HEIC images in resources/images/ to JPEG (max 800px),
# then deletes everything that isn't a JPEG, PNG, or GIF.

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
IMAGES_DIR="$(dirname "$SCRIPT_DIR")/resources/images"

echo "Processing images in: $IMAGES_DIR"
echo ""

# ── 1. Convert HEIC → JPEG ────────────────────────────────────────────────────
HEIC_COUNT=0
while IFS= read -r -d '' heic; do
  base="${heic%.*}"
  out="${base}.jpg"
  echo "Converting: $(basename "$heic") → $(basename "$out")"
  sips -s format jpeg -Z 800 "$heic" --out "$out" --setProperty formatOptions 85 > /dev/null
  rm "$heic"
  (( HEIC_COUNT++ )) || true
done < <(find "$IMAGES_DIR" -iname "*.heic" -print0)

echo "$HEIC_COUNT HEIC file(s) converted."
echo ""

# ── 2. Resize any existing JPEG/PNG that is larger than 800px ─────────────────
RESIZE_COUNT=0
while IFS= read -r -d '' img; do
  WIDTH=$(sips -g pixelWidth "$img" 2>/dev/null | awk '/pixelWidth/ {print $2}')
  HEIGHT=$(sips -g pixelHeight "$img" 2>/dev/null | awk '/pixelHeight/ {print $2}')
  if [[ "$WIDTH" -gt 800 || "$HEIGHT" -gt 800 ]]; then
    echo "Resizing: $(basename "$img") (${WIDTH}x${HEIGHT})"
    sips -Z 800 "$img" > /dev/null
    (( RESIZE_COUNT++ )) || true
  fi
done < <(find "$IMAGES_DIR" \( -iname "*.jpg" -o -iname "*.jpeg" -o -iname "*.png" \) -print0)

echo "$RESIZE_COUNT image(s) resized."
echo ""

# ── 3. Delete everything that isn't a keeper (JPEG, PNG, GIF) ─────────────────
DELETED_COUNT=0
while IFS= read -r -d '' f; do
  echo "Deleting:  $(basename "$f")"
  rm "$f"
  (( DELETED_COUNT++ )) || true
done < <(find "$IMAGES_DIR" -type f \
  ! -iname "*.jpg" \
  ! -iname "*.jpeg" \
  ! -iname "*.png" \
  ! -iname "*.gif" \
  ! -name ".gitkeep" \
  -print0)

echo "$DELETED_COUNT extra file(s) deleted."
echo ""
echo "Done. Final contents:"
find "$IMAGES_DIR" -type f | sort | sed "s|$IMAGES_DIR/||"
