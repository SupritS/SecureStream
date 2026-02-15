# SecureStream API

Production-grade FastAPI backend for a CCTV/camera broadcasting platform with WebRTC support.

## Features

- **RESTful APIs** for camera management and streaming
- **WebRTC Signaling** endpoints for peer-to-peer connections
- **WebSocket** support for real-time event broadcasting
- **Modular Architecture** ready for scaling
- **Type-safe** with Pydantic models
- **Async/Await** throughout for high performance

## Architecture

The backend acts as a control plane for WebRTC-based broadcasting:
- Cameras stream via RTSP into a media server (Ant Media or Janus)
- Users consume streams via WebRTC
- Backend manages signaling, authentication, and stream lifecycle

## Project Structure

```
app/
 ├── main.py                 # FastAPI application entry point
 ├── core/
 │    ├── config.py         # Configuration management
 │    └── events.py         # Event system
 ├── db/
 │    ├── session.py        # Database session management
 │    ├── base.py           # SQLAlchemy declarative base
 │    └── models/           # Database models
 │         ├── user.py
 │         ├── camera.py
 │         └── stream.py
 ├── api/
 │    ├── auth.py           # Authentication endpoints
 │    ├── cameras.py        # Camera management endpoints
 │    └── streams.py        # Streaming endpoints
 ├── repositories/          # Database repository layer
 │    ├── user_repo.py
 │    ├── camera_repo.py
 │    └── stream_repo.py
 ├── services/
 │    ├── media_service.py  # Media server integration (mocked)
 │    └── signaling_service.py  # WebRTC signaling
 ├── schemas/
 │    ├── auth.py           # Auth schemas
 │    ├── user.py           # User schemas
 │    ├── camera.py         # Camera schemas
 │    └── stream.py         # Stream schemas
 └── websocket/
      └── manager.py        # WebSocket connection manager
alembic/                    # Database migrations
 └── versions/              # Migration files
```

## Quick Start

- **New to SecureStream?** Start with [SETUP_GUIDE.md](SETUP_GUIDE.md) - Complete step-by-step setup
- **Quick reference?** See [QUICKSTART.md](QUICKSTART.md) - Fast commands
- **Running without database?** See [NO_DB_SETUP.md](NO_DB_SETUP.md) - In-memory storage guide

## Installation

1. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up PostgreSQL database:
```bash
# Create database
createdb securestream

# Or using PostgreSQL client:
psql -U postgres
CREATE DATABASE securestream;
```

4. Configure environment variables:
Create a `.env` file in the project root:
```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=securestream
DB_USER=postgres
DB_PASSWORD=your_password
```

5. Run database migrations:
```bash
alembic upgrade head
```

## Running the Application

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Or use Python directly:
```bash
python -m app.main
```

The API will be available at `http://localhost:8000`

## User Story: Getting Started and Connecting Your First Camera

### As a System Administrator

**I want to** set up and run the SecureStream service so that **I can** manage CCTV cameras and enable live streaming.

#### Step 1: Initial Setup

**Story:** *"I'm setting up SecureStream for the first time"*

1. **Clone and navigate to the project:**
   ```bash
   cd /path/to/SecureStream
   ```

2. **Create a Python virtual environment:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install all dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up PostgreSQL database:**
   ```bash
   # Option 1: Using createdb command
   createdb securestream
   
   # Option 2: Using psql
   psql -U postgres
   CREATE DATABASE securestream;
   \q
   ```

5. **Create environment configuration file:**
   Create a `.env` file in the project root:
   ```env
   # Application Settings
   APP_NAME=SecureStream API
   DEBUG=true
   HOST=0.0.0.0
   PORT=8000
   
   # Database Configuration
   DB_HOST=localhost
   DB_PORT=5432
   DB_NAME=securestream
   DB_USER=postgres
   DB_PASSWORD=your_actual_password
   
   # Media Server (for future integration)
   MEDIA_SERVER_URL=http://localhost:5080
   SECRET_KEY=your-secret-key-change-in-production
   ```

6. **Run database migrations:**
   ```bash
   alembic upgrade head
   ```
   *This creates all necessary database tables (users, cameras, streams, stream_sessions).*

#### Step 2: Start the Service

**Story:** *"I want to start the SecureStream API service"*

1. **Start the FastAPI server:**
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

2. **Verify the service is running:**
   - Open your browser and visit: `http://localhost:8000/health`
   - You should see: `{"status": "healthy", "service": "SecureStream API", "version": "1.0.0"}`
   - Visit the API documentation: `http://localhost:8000/docs`

#### Step 3: Register Your First Camera

**Story:** *"I have a CCTV camera with RTSP stream and want to register it in the system"*

**Prerequisites:**
- Your camera must support RTSP streaming
- You know the RTSP URL of your camera (e.g., `rtsp://192.168.1.100:554/stream1`)
- The camera is accessible on your network

**Using the API (via Swagger UI):**

1. **Open Swagger UI:**
   - Navigate to `http://localhost:8000/docs` in your browser

2. **Register a camera:**
   - Find the `POST /cameras/register` endpoint
   - Click "Try it out"
   - Fill in the camera details:
     ```json
     {
       "name": "Front Door Camera",
       "rtsp_url": "rtsp://192.168.1.100:554/stream1",
       "location": "Building A - Main Entrance",
       "description": "Main entrance surveillance camera"
     }
     ```
   - Click "Execute"
   - **Save the camera ID** from the response (you'll need it later)

**Using cURL:**

```bash
curl -X POST "http://localhost:8000/cameras/register" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Front Door Camera",
    "rtsp_url": "rtsp://192.168.1.100:554/stream1",
    "location": "Building A - Main Entrance",
    "description": "Main entrance surveillance camera"
  }'
```

**Response example:**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "name": "Front Door Camera",
  "rtsp_url": "rtsp://192.168.1.100:554/stream1",
  "location": "Building A - Main Entrance",
  "description": "Main entrance surveillance camera",
  "status": "offline",
  "created_at": "2024-01-15T10:30:00Z",
  "updated_at": "2024-01-15T10:30:00Z"
}
```

#### Step 4: View Your Cameras

**Story:** *"I want to see all registered cameras"*

**Using Swagger UI:**
- Find `GET /cameras` endpoint
- Click "Try it out" → "Execute"

**Using cURL:**
```bash
curl -X GET "http://localhost:8000/cameras"
```

#### Step 5: Start Camera Streaming

**Story:** *"I want to start streaming from my camera"*

1. **Get your camera ID** from Step 3 (or list cameras to find it)

2. **Start the camera stream:**
   ```bash
   curl -X POST "http://localhost:8000/cameras/{camera_id}/start"
   ```
   Replace `{camera_id}` with your actual camera ID.

3. **Check camera status:**
   ```bash
   curl -X GET "http://localhost:8000/cameras/{camera_id}"
   ```
   The status should change from `"offline"` to `"streaming"`.

#### Step 6: Create a Stream for Viewing

**Story:** *"I want to create a stream that viewers can connect to"*

1. **Create a stream:**
   ```bash
   curl -X POST "http://localhost:8000/streams/create" \
     -H "Content-Type: application/json" \
     -d '{
       "camera_id": "550e8400-e29b-41d4-a716-446655440000"
     }'
   ```

2. **Response includes stream details:**
   ```json
   {
     "id": "660e8400-e29b-41d4-a716-446655440000",
     "camera_id": "550e8400-e29b-41d4-a716-446655440000",
     "stream_key": "stream_abc123def456",
     "is_live": false,
     "created_at": "2024-01-15T10:35:00Z"
   }
   ```

#### Step 7: Monitor Events (Optional)

**Story:** *"I want to receive real-time notifications about camera and stream events"*

1. **Connect to WebSocket:**
   ```javascript
   // Using JavaScript in browser console or Node.js
   const ws = new WebSocket('ws://localhost:8000/ws/events');
   
   ws.onmessage = (event) => {
     const data = JSON.parse(event.data);
     console.log('Event received:', data);
     // Events include: camera.online, camera.offline, stream.started, stream.stopped
   };
   ```

2. **Events you'll receive:**
   - `camera.online` - When a camera comes online
   - `camera.offline` - When a camera goes offline
   - `stream.started` - When streaming starts
   - `stream.stopped` - When streaming stops

### Common Workflows

#### Daily Operations

**Starting your day:**
1. Start the service: `uvicorn app.main:app --reload`
2. Check service health: `curl http://localhost:8000/health`
3. List all cameras: `curl http://localhost:8000/cameras`
4. Start cameras that need to stream: `POST /cameras/{id}/start`

**Stopping cameras:**
```bash
curl -X POST "http://localhost:8000/cameras/{camera_id}/stop"
```

**Troubleshooting:**
- Check service logs in the terminal where uvicorn is running
- Verify database connection: Check `.env` file and PostgreSQL service
- Verify camera RTSP URL is accessible: Test with VLC or ffmpeg
- Check API documentation: `http://localhost:8000/docs`

### Example: Complete Camera Setup Workflow

```bash
# 1. Start the service
uvicorn app.main:app --reload

# 2. Register camera
CAMERA_RESPONSE=$(curl -s -X POST "http://localhost:8000/cameras/register" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Parking Lot Camera",
    "rtsp_url": "rtsp://192.168.1.105:554/live",
    "location": "Parking Lot - North Side"
  }')

# 3. Extract camera ID (requires jq or manual extraction)
CAMERA_ID=$(echo $CAMERA_RESPONSE | jq -r '.id')

# 4. Start streaming
curl -X POST "http://localhost:8000/cameras/$CAMERA_ID/start"

# 5. Create stream for viewers
curl -X POST "http://localhost:8000/streams/create" \
  -H "Content-Type: application/json" \
  -d "{\"camera_id\": \"$CAMERA_ID\"}"
```

### Next Steps

- **Authentication**: Currently accepts any credentials. Implement JWT authentication for production.
- **Media Server Integration**: Connect to Ant Media Server or Janus Gateway for actual RTSP/WebRTC handling.
- **Frontend**: Build a web interface for camera management and live viewing.
- **Monitoring**: Set up monitoring and alerting for camera status changes.

## API Documentation

Once running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## API Endpoints

### Authentication
- `POST /auth/login` - Authenticate user
- `POST /auth/logout` - Logout user

### Camera Management
- `POST /cameras/register` - Register a new camera
- `GET /cameras` - List all cameras
- `GET /cameras/{camera_id}` - Get camera details
- `POST /cameras/{camera_id}/start` - Start camera streaming
- `POST /cameras/{camera_id}/stop` - Stop camera streaming

### Streaming / WebRTC Signaling
- `POST /streams/create` - Create a new stream
- `POST /streams/{stream_id}/offer` - Handle WebRTC offer
- `POST /streams/{stream_id}/answer` - Handle WebRTC answer
- `POST /streams/{stream_id}/ice` - Handle ICE candidate
- `POST /streams/sessions` - Create a stream session (track viewer)
- `POST /streams/sessions/{session_id}/end` - End a stream session

### WebSocket
- `WS /ws/events` - Real-time event broadcasting

### Health Check
- `GET /health` - Service health status

## Configuration

Configuration is managed via environment variables or `.env` file. See `app/core/config.py` for available settings.

Example `.env`:
```env
APP_NAME=SecureStream API
DEBUG=false
HOST=0.0.0.0
PORT=8000
MEDIA_SERVER_URL=http://localhost:5080
SECRET_KEY=your-secret-key-here

# Database Configuration
DB_HOST=localhost
DB_PORT=5432
DB_NAME=securestream
DB_USER=postgres
DB_PASSWORD=your_password
```

## Database

The application uses PostgreSQL with SQLAlchemy 2.0 (async) and Alembic for migrations.

### Database Models

- **User**: Stores user accounts with roles (admin/viewer)
- **Camera**: Stores camera metadata and status
- **Stream**: Stores stream information linked to cameras
- **StreamSession**: Tracks viewer connections to streams

### Running Migrations

```bash
# Create a new migration
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head

# Rollback one migration
alembic downgrade -1

# View migration history
alembic history
```

## Development Notes

- **Database**: PostgreSQL with async SQLAlchemy 2.0. All data is persisted in the database.
- **Media Server**: Integration is mocked. TODO comments show where actual Ant Media/Janus API calls should be implemented.
- **Authentication**: Currently accepts any credentials. TODO comments indicate where JWT and database authentication should be added.
- **Permissions**: Authorization checks are not yet implemented. TODO comments mark where permission checks should be added.

## Docker Deployment

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app/ ./app/

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## License

MIT
