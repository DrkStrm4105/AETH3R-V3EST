#!/bin/bash
# Start both Node/Express and Flask servers

# Start Flask backend on port 5001
python app.py &
FLASK_PID=$!
echo "Flask started with PID: $FLASK_PID"

# Wait a moment for Flask to initialize
sleep 2

# Start Node/Express on port 5000  
npm run dev &
NODE_PID=$!
echo "Node/Express started with PID: $NODE_PID"

# Wait for both processes
wait $FLASK_PID $NODE_PID
