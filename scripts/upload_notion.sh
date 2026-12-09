#!/usr/bin/env bash
# Usage: upload_notion.sh <upload_url> <authorization_header_value> <file> [filename]
# Sends one file to the short-lived URL from notion-create-file-upload (expires ~5-10 min).
# Prints suggested_markdown (<image source="file-upload://..."/>) on success; exit 1 otherwise.
set -euo pipefail
url="$1"; auth="$2"; file="$3"; name="${4:-$(basename "$file")}"
[[ -f "$file" ]] || { echo "FAIL no file: $file" >&2; exit 1; }
out=$(curl -s -X POST "$url" -H "authorization: $auth" -F "file=@$file;filename=$name")
echo "$out" | python3 -I -c 'import sys,json; d=json.load(sys.stdin); assert d.get("status")=="uploaded", d; print(d["suggested_markdown"])' \
  || { echo "FAIL $out" >&2; exit 1; }
