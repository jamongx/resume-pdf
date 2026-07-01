#!/usr/bin/env bash
set -euo pipefail

if [ $# -lt 1 ]; then
    echo "Usage: $0 <markdown-file>"
    echo "Example: $0 /path/to/20260416_JasonYang_Resume_PulseMedica.md"
    exit 1
fi

cd "$(dirname "$0")"
poetry run resume --input "$1"
