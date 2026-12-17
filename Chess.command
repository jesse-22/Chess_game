#!/bin/bash

PROJECT_DIR="$(cd "$(dirname "$0")" && pwd)"
exec python3 "$PROJECT_DIR/chess.py"
