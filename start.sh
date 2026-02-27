#!/bin/bash

echo "Starting AI Chat Platform..."

cd backend

if [ ! -d "data" ]; then
  mkdir -p data
fi

if [ ! -f ".env" ]; then
  cp .env.example .env
  echo "Created .env file from .env.example"
  echo "Please configure your OPENAI_API_KEY in backend/.env"
fi

if command -v python3 &> /dev/null; then
  python3 -m venv venv 2>/dev/null || true
  source venv/bin/activate 2>/dev/null || true
  pip install -r requirements.txt --quiet
fi

uvicorn app.main:app --host 0.0.0.0 --port 8000 &
BACKEND_PID=$!

cd ../frontend

if [ -f "package.json" ]; then
  npm install --silent 2>/dev/null || true
  npm run dev &
  FRONTEND_PID=$!
fi

echo "Backend running on http://localhost:8000"
echo "Frontend running on http://localhost:3000"

trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null" EXIT
wait
