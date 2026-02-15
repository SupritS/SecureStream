"""WebSocket connection manager for event broadcasting."""
from typing import Set, Dict, Any
from fastapi import WebSocket
import json
from app.core.events import Event


class WebSocketManager:
    """Manages WebSocket connections and broadcasts events."""
    
    def __init__(self):
        """Initialize WebSocket manager."""
        self.active_connections: Set[WebSocket] = set()
    
    async def connect(self, websocket: WebSocket) -> None:
        """
        Accept a new WebSocket connection.
        
        Args:
            websocket: WebSocket connection
        """
        await websocket.accept()
        self.active_connections.add(websocket)
    
    def disconnect(self, websocket: WebSocket) -> None:
        """
        Remove a WebSocket connection.
        
        Args:
            websocket: WebSocket connection
        """
        self.active_connections.discard(websocket)
    
    async def send_personal_message(
        self, 
        message: Dict[str, Any], 
        websocket: WebSocket
    ) -> None:
        """
        Send a message to a specific WebSocket connection.
        
        Args:
            message: Message to send
            websocket: Target WebSocket connection
        """
        try:
            await websocket.send_json(message)
        except Exception:
            # Connection might be closed, remove it
            self.disconnect(websocket)
    
    async def broadcast_event(self, event: Event) -> None:
        """
        Broadcast an event to all connected WebSocket clients.
        
        Args:
            event: Event to broadcast
        """
        message = event.model_dump()
        disconnected = set()
        
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception:
                disconnected.add(connection)
        
        # Remove disconnected clients
        for connection in disconnected:
            self.disconnect(connection)
    
    async def broadcast_json(self, message: Dict[str, Any]) -> None:
        """
        Broadcast a JSON message to all connected clients.
        
        Args:
            message: JSON message to broadcast
        """
        disconnected = set()
        
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception:
                disconnected.add(connection)
        
        # Remove disconnected clients
        for connection in disconnected:
            self.disconnect(connection)


# Singleton instance
websocket_manager = WebSocketManager()
