# Quick Start Guide: Running SecureStream and Connecting Cameras

## 🚀 Quick Setup (5 minutes)

### Prerequisites
- Python 3.11+
- PostgreSQL 12+
- A camera with RTSP support (or use a test RTSP stream)

### Step 1: Install and Configure

```bash
# 1. Create virtual environment
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Create database
createdb securestream

# 4. Create .env file
cat > .env << EOF
DB_HOST=localhost
DB_PORT=5432
DB_NAME=securestream
DB_USER=postgres
DB_PASSWORD=postgres
DEBUG=true
EOF

# 5. Run migrations
alembic upgrade head
```

### Step 2: Start the Service

```bash
uvicorn app.main:app --reload
```

✅ Service is running at `http://localhost:8000`
✅ API docs at `http://localhost:8000/docs`

### Step 3: Register Your First Camera

**Using Swagger UI (Recommended):**
1. Open `http://localhost:8000/docs`
2. Find `POST /cameras/register`
3. Click "Try it out"
4. Enter camera details:
   ```json
   {
     "name": "My First Camera",
     "rtsp_url": "rtsp://your-camera-ip:554/stream",
     "location": "Office Building"
   }
   ```
5. Click "Execute"
6. **Copy the camera ID** from the response

**Using cURL:**
```bash
curl -X POST "http://localhost:8000/cameras/register" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "My First Camera",
    "rtsp_url": "rtsp://192.168.1.100:554/stream1",
    "location": "Office Building"
  }'
```

### Step 4: Start Streaming

Replace `{camera_id}` with the ID from Step 3:

```bash
curl -X POST "http://localhost:8000/cameras/{camera_id}/start"
```

Check status:
```bash
curl "http://localhost:8000/cameras/{camera_id}"
```

### Step 5: Create a Viewable Stream

```bash
curl -X POST "http://localhost:8000/streams/create" \
  -H "Content-Type: application/json" \
  -d '{"camera_id": "{camera_id}"}'
```

## 📋 Common Commands

### List all cameras
```bash
curl http://localhost:8000/cameras
```

### Get camera details
```bash
curl http://localhost:8000/cameras/{camera_id}
```

### Stop camera streaming
```bash
curl -X POST "http://localhost:8000/cameras/{camera_id}/stop"
```

### Check service health
```bash
curl http://localhost:8000/health
```

## 🔍 Troubleshooting

**Service won't start:**
- Check PostgreSQL is running: `pg_isready`
- Verify `.env` file exists and has correct database credentials
- Check port 8000 is not in use: `lsof -i :8000`

**Database connection error:**
- Verify PostgreSQL is installed and running
- Check database exists: `psql -l | grep securestream`
- Verify credentials in `.env` file

**Camera registration fails:**
- Verify RTSP URL format: `rtsp://ip:port/path`
- Test RTSP URL with VLC: `vlc rtsp://your-camera-url`
- Check camera is accessible on network

**Camera won't start streaming:**
- Verify camera status is not "error"
- Check RTSP URL is correct and accessible
- Review service logs for error messages

## 🎯 Example: Complete Workflow

```bash
# Terminal 1: Start service
uvicorn app.main:app --reload

# Terminal 2: Register and start camera
CAMERA_ID=$(curl -s -X POST "http://localhost:8000/cameras/register" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Test Camera",
    "rtsp_url": "rtsp://example.com/stream"
  }' | python3 -c "import sys, json; print(json.load(sys.stdin)['id'])")

echo "Camera ID: $CAMERA_ID"

# Start streaming
curl -X POST "http://localhost:8000/cameras/$CAMERA_ID/start"

# Create stream
curl -X POST "http://localhost:8000/streams/create" \
  -H "Content-Type: application/json" \
  -d "{\"camera_id\": \"$CAMERA_ID\"}"
```

## 📚 Next Steps

- Read full documentation in `README.md`
- Explore API documentation at `http://localhost:8000/docs`
- Set up WebSocket connection for real-time events
- Integrate with media server (Ant Media/Janus) for actual streaming

## 💡 Tips

- Use Swagger UI (`/docs`) for interactive API testing
- Monitor WebSocket events for real-time camera status
- Keep camera IDs handy - you'll need them frequently
- Check service logs for detailed error messages