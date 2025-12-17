from fastapi import WebSocket
from typing import Dict, List
import json


class ConnectionManager:
    """Manages WebSocket connections for chat sessions."""
    
    def __init__(self):
        # user_id -> list of WebSocket connections (user can have multiple tabs)
        self.user_connections: Dict[str, List[WebSocket]] = {}
        # Set of admin WebSocket connections watching a specific user_id
        self.admin_connections: Dict[str, List[WebSocket]] = {}
        # Notification connections for real-time unread updates
        self.user_notification_connections: Dict[str, List[WebSocket]] = {}
        self.admin_notification_connections: List[WebSocket] = []
        # Alert connections for real-time device alerts (user_id -> list of WebSocket)
        self.alert_connections: Dict[str, List[WebSocket]] = {}
    
    async def connect_user(self, websocket: WebSocket, user_id: str):
        """Connect a user's WebSocket."""
        await websocket.accept()
        if user_id not in self.user_connections:
            self.user_connections[user_id] = []
        self.user_connections[user_id].append(websocket)
    
    async def connect_admin(self, websocket: WebSocket, user_id: str):
        """Connect an admin's WebSocket to a specific user's chat."""
        await websocket.accept()
        if user_id not in self.admin_connections:
            self.admin_connections[user_id] = []
        self.admin_connections[user_id].append(websocket)

    async def connect_user_notifications(self, websocket: WebSocket, user_id: str):
        """Connect a user's notification WebSocket."""
        await websocket.accept()
        if user_id not in self.user_notification_connections:
            self.user_notification_connections[user_id] = []
        self.user_notification_connections[user_id].append(websocket)

    async def connect_admin_notifications(self, websocket: WebSocket):
        """Connect an admin's notification WebSocket."""
        await websocket.accept()
        self.admin_notification_connections.append(websocket)
    
    def disconnect_user(self, websocket: WebSocket, user_id: str):
        """Disconnect a user's WebSocket."""
        if user_id in self.user_connections:
            if websocket in self.user_connections[user_id]:
                self.user_connections[user_id].remove(websocket)
            if not self.user_connections[user_id]:
                del self.user_connections[user_id]
    
    def disconnect_admin(self, websocket: WebSocket, user_id: str):
        """Disconnect an admin's WebSocket from a user's chat."""
        if user_id in self.admin_connections:
            if websocket in self.admin_connections[user_id]:
                self.admin_connections[user_id].remove(websocket)
            if not self.admin_connections[user_id]:
                del self.admin_connections[user_id]

    def disconnect_user_notifications(self, websocket: WebSocket, user_id: str):
        """Disconnect a user's notification WebSocket."""
        if user_id in self.user_notification_connections:
            if websocket in self.user_notification_connections[user_id]:
                self.user_notification_connections[user_id].remove(websocket)
            if not self.user_notification_connections[user_id]:
                del self.user_notification_connections[user_id]

    def disconnect_admin_notifications(self, websocket: WebSocket):
        """Disconnect an admin's notification WebSocket."""
        if websocket in self.admin_notification_connections:
            self.admin_notification_connections.remove(websocket)
    
    async def send_to_user(self, user_id: str, message: dict):
        """Send a message to all connections of a specific user."""
        if user_id in self.user_connections:
            message_json = json.dumps(message, default=str)
            disconnected = []
            for connection in self.user_connections[user_id]:
                try:
                    await connection.send_text(message_json)
                except Exception:
                    disconnected.append(connection)
            for conn in disconnected:
                self.disconnect_user(conn, user_id)
    
    async def send_to_admins(self, user_id: str, message: dict):
        """Send a message to all admins watching a specific user's chat."""
        if user_id in self.admin_connections:
            message_json = json.dumps(message, default=str)
            disconnected = []
            for connection in self.admin_connections[user_id]:
                try:
                    await connection.send_text(message_json)
                except Exception:
                    disconnected.append(connection)
            for conn in disconnected:
                self.disconnect_admin(conn, user_id)
    
    async def broadcast_to_chat(self, user_id: str, message: dict):
        """Broadcast a message to both user and all admins in the chat."""
        await self.send_to_user(user_id, message)
        await self.send_to_admins(user_id, message)

    async def notify_user_new_message(self, user_id: str, unread_count: int):
        """Notify user of new message with unread count."""
        if user_id in self.user_notification_connections:
            message = json.dumps({"type": "unread_update", "unread_count": unread_count})
            disconnected = []
            for conn in self.user_notification_connections[user_id]:
                try:
                    await conn.send_text(message)
                except Exception:
                    disconnected.append(conn)
            for conn in disconnected:
                self.disconnect_user_notifications(conn, user_id)

    async def notify_admins_new_message(self, user_id: str, unread_count: int):
        """Notify all admins of new message from a user."""
        message = json.dumps({"type": "unread_update", "user_id": user_id, "unread_count": unread_count})
        disconnected = []
        for conn in self.admin_notification_connections:
            try:
                await conn.send_text(message)
            except Exception:
                disconnected.append(conn)
        for conn in disconnected:
            self.disconnect_admin_notifications(conn)

    async def connect_alert(self, websocket: WebSocket, user_id: str):
        """Connect a user's WebSocket for receiving device alerts."""
        await websocket.accept()
        if user_id not in self.alert_connections:
            self.alert_connections[user_id] = []
        self.alert_connections[user_id].append(websocket)
        print(f"[ConnectionManager] User {user_id} connected to alerts. Total connections for user: {len(self.alert_connections[user_id])}")

    def disconnect_alert(self, websocket: WebSocket, user_id: str):
        """Disconnect a user's alert WebSocket."""
        if user_id in self.alert_connections:
            if websocket in self.alert_connections[user_id]:
                self.alert_connections[user_id].remove(websocket)
            if not self.alert_connections[user_id]:
                del self.alert_connections[user_id]
        print(f"[ConnectionManager] User {user_id} disconnected from alerts.")

    async def send_alert(self, user_id: str, alert: dict):
        """Send an alert to all connections of a specific user."""
        print(f"[ConnectionManager] Attempting to send alert to user {user_id}. Active users: {list(self.alert_connections.keys())}")
        if user_id in self.alert_connections:
            message_json = json.dumps(alert, default=str)
            disconnected = []
            print(f"[ConnectionManager] Sending to {len(self.alert_connections[user_id])} connections for user {user_id}")
            for connection in self.alert_connections[user_id]:
                try:
                    await connection.send_text(message_json)
                except Exception as e:
                    print(f"[ConnectionManager] Error sending to connection: {e}")
                    disconnected.append(connection)
            for conn in disconnected:
                self.disconnect_alert(conn, user_id)
        else:
            print(f"[ConnectionManager] User {user_id} not found in alert_connections.")

    async def broadcast_alert_to_all(self, alert: dict):
        """Broadcast an alert to all connected users (for admin-level alerts)."""
        message_json = json.dumps(alert, default=str)
        for user_id in list(self.alert_connections.keys()):
            disconnected = []
            for connection in self.alert_connections.get(user_id, []):
                try:
                    await connection.send_text(message_json)
                except Exception:
                    disconnected.append(connection)
            for conn in disconnected:
                self.disconnect_alert(conn, user_id)


# Global connection manager instance
manager = ConnectionManager()
