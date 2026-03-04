#!/bin/bash

# Kill all background processes on exit
trap 'kill $(jobs -p)' EXIT

echo "Starting Backend API (FastAPI)..."
source backend/venv/bin/activate
uvicorn backend.main:app --reload --port 8000 &

echo "Starting Frontend UI (Next.js)..."
cd frontend
npm run dev -- -p 3000 &
cd ..

echo ""
echo "RecovaryAI is running!"
echo "➡️ Frontend: http://localhost:3000"
echo "➡️ Backend: http://localhost:8000"
echo ""
echo "Press Ctrl+C to stop all services."

# Wait for background jobs to finish
wait
