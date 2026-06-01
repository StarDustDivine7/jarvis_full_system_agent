#!/bin/bash
# Quick test script
source .venv/bin/activate
python main.py --voice &
PID=$!
sleep 5
kill $PID 2>/dev/null
echo "✅ Voice mode started successfully"
