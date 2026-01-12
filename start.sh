#!/usr/bin/env bash
set -euo pipefail
# KPI System - Full Stack Startup Script (macOS/Linux)

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

echo "=========================================="
echo "KPI WORK ORDER SYSTEM - STARTUP"
echo "=========================================="

# Check Python
echo "Checking Python..."
if ! command -v python3 >/dev/null 2>&1; then
    echo "❌ Python 3 is required but not installed"
    exit 1
fi

# Check Node.js
echo "Checking Node.js..."
if ! command -v node >/dev/null 2>&1; then
    echo "❌ Node.js is required but not installed"
    exit 1
fi

echo "✅ Python and Node.js found"
echo ""

# Virtual environment
VENV_DIR=".venv"
PY_BIN="$VENV_DIR/bin/python"
if [ ! -d "$VENV_DIR" ]; then
    echo "Creating virtual environment..."
    python3 -m venv "$VENV_DIR"
fi

# Install Python dependencies
echo "Installing Python dependencies from requirements.txt..."
"$PY_BIN" -m pip install --upgrade pip
"$PY_BIN" -m pip install -r requirements.txt

# Install Node dependencies if needed
if [ ! -d "node_modules" ]; then
    echo "Installing Node dependencies..."
    npm install
fi

API_PORT="${API_PORT:-5000}"
FRONTEND_ORIGINS="${FRONTEND_ORIGINS:-http://localhost:5173}"
VITE_API_URL="${VITE_API_URL:-http://localhost:${API_PORT}/api}"

echo "=========================================="
echo "STARTING SERVICES"
echo "=========================================="

echo "Starting Backend API Server (port ${API_PORT})..."
API_PORT="$API_PORT" FLASK_DEBUG="false" FRONTEND_ORIGINS="$FRONTEND_ORIGINS" \
    "$PY_BIN" backend_api.py &
BACKEND_PID=$!
sleep 2

echo "Starting Frontend Development Server (port 5173) with VITE_API_URL=$VITE_API_URL..."
VITE_API_URL="$VITE_API_URL" npm run dev &
FRONTEND_PID=$!

echo "Backend PID: $BACKEND_PID"
echo "Frontend PID: $FRONTEND_PID"
echo "Frontend:  http://localhost:5173"
echo "Backend:   http://localhost:${API_PORT}/api"

cleanup() {
  echo "\nStopping services..."
  kill "$BACKEND_PID" "$FRONTEND_PID" 2>/dev/null || true
}
trap cleanup EXIT

wait
