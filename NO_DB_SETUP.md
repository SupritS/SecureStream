# Running SecureStream Without Database

This guide explains how to run SecureStream without a PostgreSQL database, using in-memory storage instead.

## Quick Start (No Database Required)

### Option 1: Disable Database via Environment Variable

Create a `.env` file:

```env
USE_DATABASE=false
```

### Option 2: Set Environment Variable

```bash
export USE_DATABASE=false
```

### Option 3: Don't Set Up Database

If you don't configure database credentials or the database is unavailable, the application will automatically fall back to in-memory storage.

## Running the Application

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Start the service:**
   ```bash
   uvicorn app.main:app --reload
   ```

   The application will:
   - Try to connect to the database
   - If unavailable or disabled, automatically use in-memory storage
   - Log the storage mode on startup

3. **Check storage mode:**
   ```bash
   curl http://localhost:8000/health
   ```
   
   Response will show:
   ```json
   {
     "status": "healthy",
     "service": "SecureStream API",
     "version": "1.0.0",
     "storage_mode": "memory",
     "database_available": false
   }
   ```

4. **Check storage info:**
   ```bash
   curl http://localhost:8000/cameras/info/storage-mode
   ```

## Features Available in In-Memory Mode

✅ All camera management operations
✅ Stream creation and management
✅ WebRTC signaling
✅ WebSocket events
✅ All API endpoints

## Limitations of In-Memory Storage

⚠️ **Data is lost on restart** - All cameras, streams, and sessions are cleared when the application stops

⚠️ **No persistence** - Data only exists in memory during runtime

⚠️ **Single instance** - Cannot share data across multiple application instances

## When to Use In-Memory Storage

- Development and testing
- Quick demos and prototypes
- When database setup is not possible
- Temporary deployments
- Learning and experimentation

## Switching Between Modes

### From Database to In-Memory

1. Set `USE_DATABASE=false` in `.env`
2. Restart the application
3. Data will be stored in memory

### From In-Memory to Database

1. Set up PostgreSQL database
2. Run migrations: `alembic upgrade head`
3. Set `USE_DATABASE=true` in `.env` (or remove the setting)
4. Restart the application
5. Data will be persisted in the database

## Example: Complete No-DB Workflow

```bash
# 1. Set environment
export USE_DATABASE=false

# 2. Start service
uvicorn app.main:app --reload

# 3. Register a camera
curl -X POST "http://localhost:8000/cameras/register" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Test Camera",
    "rtsp_url": "rtsp://example.com/stream"
  }'

# 4. List cameras
curl http://localhost:8000/cameras

# 5. Start streaming
curl -X POST "http://localhost:8000/cameras/{camera_id}/start"
```

## Troubleshooting

**Application won't start:**
- Check logs for error messages
- Verify Python dependencies are installed
- Ensure port 8000 is available

**Storage mode not switching:**
- Restart the application after changing `USE_DATABASE`
- Check application logs for storage mode messages
- Verify `.env` file is in the project root

**Data disappears:**
- This is expected in in-memory mode
- Data is only available during application runtime
- Use database mode for persistence

## Notes

- The application automatically detects database availability
- If database connection fails, it gracefully falls back to memory
- All API endpoints work the same regardless of storage mode
- Storage mode is logged on startup and available via `/health` endpoint
