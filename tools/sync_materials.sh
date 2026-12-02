#!/bin/bash
# Копирует новые и изменённые материалы курса в materials/
# и делает текстовые версии (.txt) в materials/text/.
# Запуск: bash tools/sync_materials.sh [папка_с_материалами]
set -euo pipefail

SRC="${1:-$HOME/S1/Introduction to Online Analysis and Data Mining}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DST="$ROOT/materials"
mkdir -p "$DST/text"

# rsync копирует только новые и изменённые файлы, служебные файлы пропускает
rsync -a --itemize-changes \
  --exclude '.DS_Store' --exclude '~$*' \
  --include '*/' --include '*.pptx' --include '*.docx' --include '*.pdf' \
  --include '*.xlsx' --include '*.csv' --exclude '*' \
  "$SRC/" "$DST/" | grep -v '^\.d' || true

# Текстовые версии для pptx/docx, только если оригинал новее
find "$DST" -path "$DST/text" -prune -o -type f \( -name '*.pptx' -o -name '*.docx' \) -print |
while IFS= read -r f; do
  name="$(basename "${f%.*}").txt"
  out="$DST/text/$name"
  if [ ! -f "$out" ] || [ "$f" -nt "$out" ]; then
    python3 -I "$ROOT/tools/extract_text.py" "$f" "$out" >/dev/null
    echo "text: $name"
  fi
done
echo "Готово: $DST"
