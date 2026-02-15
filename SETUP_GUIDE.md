# Complete Setup Guide: Running SecureStream and Setting Up RTSP Cameras

## 📋 Prerequisites

Before you start, make sure you have:

- **Python 3.11+** installed
- **PostgreSQL** (optional - app can run without it)
- **RTSP camera** or RTSP stream URL
- **Network access** to your camera

---

## 🚀 Step 1: Install Dependencies

```bash
# Navigate to project directory
cd /home/supritsalvi/projects/SecureStream

# Create virtual environment (recommended)
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install required packages
pip install -r requirements.txt
```

---

## 🗄️ Step 2: Database Setup (Optional)

### Option A: Run WITHOUT Database (Easiest)

Create a `.env` file in the project root:

```bash
cat > .env << EOF
USE_DATABASE=false
DEBUG=true
EOF
```

**That's it!** The app will use in-memory storage. Data will be lost on restart, but perfect for testing.

### Option B: Run WITH Database (For Production)

1. **Install PostgreSQL:**
   ```bash
   # Ubuntu/Debian
   sudo apt-get install postgresql postgresql-contrib
   
   # macOS
   brew install postgresql
   ```

2. **Create database:**
   ```bash
   # Start PostgreSQL service
   sudo systemctl start postgresql  # Linux
   # or
   brew services start postgresql    # macOS
   
   # Create database
   createdb securestream
   # Or using psql:
   psql -U postgres
   CREATE DATABASE securestream;
   \q
   ```

3. **Create `.env` file:**
   ```bash
   cat > .env << EOF
   USE_DATABASE=true
   DB_HOST=localhost
   DB_PORT=5432
   DB_NAME=securestream
   DB_USER=postgres
   DB_PASSWORD=your_password
   DEBUG=true
   EOF
   ```

4. **Run migrations:**
   ```bash
   alembic upgrade head
   ```

---

## 🎬 Step 3: Start the Application

```bash
# Make sure virtual environment is activated
source venv/bin/activate

# Start the server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

You should see:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Storage mode: memory  (or database)
```

**✅ Application is running!**

---

## 🔍 Step 4: Verify Installation

Open your browser or use curl:

```bash
# Check health
curl http://localhost:8000/health

# Should return:
# {
#   "status": "healthy",
#   "service": "SecureStream API",
#   "version": "1.0.0",
#   "storage_mode": "memory",
#   "database_available": false
# }
```

**Or visit:** `http://localhost:8000/docs` for interactive API documentation

---

## 📹 Step 5: Set Up RTSP Camera

### Understanding RTSP URLs

RTSP (Real-Time Streaming Protocol) URLs typically look like:
```
rtsp://username:password@ip_address:port/stream_path
```

### Common RTSP URL Formats:

1. **Hikvision cameras:**
   ```
   rtsp://admin:password@192.168.1.100:554/Streaming/Channels/101
   ```

2. **Dahua cameras:**
   ```
   rtsp://admin:password@192.168.1.100:554/cam/realmonitor?channel=1&subtype=0
   ```

3. **Generic IP cameras:**
   ```
   rtsp://192.168.1.100:554/stream1
   rtsp://192.168.1.100:8554/live
   ```

4. **Test streams (for testing without physical camera):**
   ```
   rtsp://wowzaec2demo.streamlock.net/vod/mp4:BigBuckBunny_115k.mp4
   ```

### Finding Your Camera's RTSP URL

1. **Check camera documentation** - Most cameras include RTSP URL format
2. **Check camera web interface** - Log into camera's web UI (usually `http://camera-ip`)
3. **Use ONVIF Device Manager** - Tool to discover camera capabilities
4. **Check manufacturer defaults:**
   - Hikvision: Port 554, path `/Streaming/Channels/101`
   - Dahua: Port 554, path `/cam/realmonitor?channel=1&subtype=0`
   - Axis: Port 554, path `/axis-media/media.amp`

### Test RTSP URL Before Registering

**Using VLC:**
```bash
# Install VLC
sudo apt-get install vlc  # Linux
brew install vlc           # macOS

# Test stream
vlc rtsp://your-camera-url
```

**Using ffmpeg:**
```bash
ffmpeg -i rtsp://your-camera-url -t 10 test.mp4
```

---

## 📝 Step 6: Register Your Camera

### Method 1: Using Swagger UI (Recommended)

1. **Open Swagger UI:**
   ```
   http://localhost:8000/docs
   ```

2. **Find `POST /cameras/register`** endpoint

3. **Click "Try it out"**

4. **Enter camera details:**
   ```json
   {
     "name": "Front Door Camera",
     "rtsp_url": "rtsp://admin:password@192.168.1.100:554/stream1",
     "location": "Building A - Main Entrance",
     "description": "Main entrance surveillance"
   }
   ```

5. **Click "Execute"**

6. **Copy the camera ID** from the response (you'll need it later)

### Method 2: Using cURL

```bash
curl -X POST "http://localhost:8000/cameras/register" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Front Door Camera",
    "rtsp_url": "rtsp://admin:password@192.168.1.100:554/stream1",
    "location": "Building A - Main Entrance",
    "description": "Main entrance surveillance"
  }'
```

**Response example:**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "name": "Front Door Camera",
  "rtsp_url": "rtsp://admin:password@192.168.1.100:554/stream1",
  "location": "Building A - Main Entrance",
  "description": "Main entrance surveillance",
  "status": "offline",
  "created_at": "2024-01-15T10:30:00Z",
  "updated_at": "2024-01-15T10:30:00Z"
}
```

**💡 Save the `id` field - you'll need it for next steps!**

---

## ▶️ Step 7: Start Camera Streaming

Replace `{camera_id}` with the ID from Step 6:

### Using Swagger UI:
1. Find `POST /cameras/{camera_id}/start`
2. Enter your camera ID
3. Click "Execute"

### Using cURL:
```bash
curl -X POST "http://localhost:8000/cameras/550e8400-e29b-41d4-a716-446655440000/start"
```

**Response:**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "name": "Front Door Camera",
  "status": "streaming",
  ...
}
```

---

## 📊 Step 8: Verify Camera Status

```bash
# List all cameras
curl http://localhost:8000/cameras

# Get specific camera
curl http://localhost:8000/cameras/550e8400-e29b-41d4-a716-446655440000
```

---

## 🎥 Step 9: Create a Stream for Viewing

```bash
curl -X POST "http://localhost:8000/streams/create" \
  -H "Content-Type: application/json" \
  -d '{
    "camera_id": "550e8400-e29b-41d4-a716-446655440000"
  }'
```

**Response:**
```json
{
  "id": "660e8400-e29b-41d4-a716-446655440000",
  "camera_id": "550e8400-e29b-41d4-a716-446655440000",
  "stream_key": "stream_abc123def456",
  "is_live": false,
  "created_at": "2024-01-15T10:35:00Z"
}
```

---

## 🔧 Common Issues and Solutions

### Issue 1: "Database connection failed"
**Solution:** Set `USE_DATABASE=false` in `.env` file

### Issue 2: "Camera not found"
**Solution:** 
- Check camera ID is correct
- List cameras: `curl http://localhost:8000/cameras`
- Verify camera was registered successfully

### Issue 3: "RTSP URL not accessible"
**Solution:**
- Test RTSP URL with VLC first
- Check camera IP address is correct
- Verify network connectivity: `ping camera-ip`
- Check camera credentials (username/password)
- Verify RTSP port (usually 554)
- Check firewall settings

### Issue 4: "Port 8000 already in use"
**Solution:**
```bash
# Use different port
uvicorn app.main:app --reload --port 8001

# Or kill process using port 8000
lsof -ti:8000 | xargs kill -9
```

### Issue 5: "Module not found"
**Solution:**
```bash
# Make sure virtual environment is activated
source venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt
```

---

## 📋 Quick Reference Commands

```bash
# Start application
uvicorn app.main:app --reload

# Register camera
curl -X POST "http://localhost:8000/cameras/register" \
  -H "Content-Type: application/json" \
  -d '{"name": "My Camera", "rtsp_url": "rtsp://..."}'

# List cameras
curl http://localhost:8000/cameras

# Start camera
curl -X POST "http://localhost:8000/cameras/{camera_id}/start"

# Stop camera
curl -X POST "http://localhost:8000/cameras/{camera_id}/stop"

# Check health
curl http://localhost:8000/health

# Check storage mode
curl http://localhost:8000/cameras/info/storage-mode
```

---

## 🎯 Complete Example Workflow

```bash
# 1. Start application
uvicorn app.main:app --reload

# 2. Register camera (in another terminal)
CAMERA_RESPONSE=$(curl -s -X POST "http://localhost:8000/cameras/register" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Test Camera",
    "rtsp_url": "rtsp://wowzaec2demo.streamlock.net/vod/mp4:BigBuckBunny_115k.mp4"
  }')

# 3. Extract camera ID (requires jq)
CAMERA_ID=$(echo $CAMERA_RESPONSE | jq -r '.id')
echo "Camera ID: $CAMERA_ID"

# 4. Start streaming
curl -X POST "http://localhost:8000/cameras/$CAMERA_ID/start"

# 5. Create stream
curl -X POST "http://localhost:8000/streams/create" \
  -H "Content-Type: application/json" \
  -d "{\"camera_id\": \"$CAMERA_ID\"}"

# 6. Check status
curl "http://localhost:8000/cameras/$CAMERA_ID"
```

---

## 📚 Next Steps

- Read `README.md` for detailed API documentation
- Read `NO_DB_SETUP.md` for in-memory storage details
- Explore API documentation at `http://localhost:8000/docs`
- Set up WebSocket connection for real-time events
- Integrate with media server (Ant Media/Janus) for actual streaming

---

## 💡 Tips

1. **Always test RTSP URL with VLC first** before registering
2. **Use Swagger UI** (`/docs`) for interactive testing
3. **Check application logs** for detailed error messages
4. **Save camera IDs** - you'll need them frequently
5. **Use in-memory mode** for quick testing without database setup

---

## 🆘 Need Help?

- Check application logs in the terminal
- Visit API docs: `http://localhost:8000/docs`
- Review error messages in API responses
- Test RTSP URL independently with VLC
