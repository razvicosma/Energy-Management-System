from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query, HTTPException
from typing import Optional
from datetime import datetime
import uuid
import json
import jwt
import os

from schemas.message import Message, MessageCreate, SenderType
from services.connection_manager import manager
from services.ai_service import AIService
import asyncio


import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter()

# In-memory message storage: user_id -> list of messages
message_store: dict[str, list[dict]] = {}

JWT_SECRET = os.getenv("JWT_SECRET", "your-secret-key")


def decode_token(token: str) -> dict:
    """Decode JWT token and return payload."""
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")


def get_messages(user_id: str) -> list[dict]:
    """Get all messages for a user."""
    return message_store.get(user_id, [])



# Simple keyword-based rules
RULES = {
    "hello": "Hello! How can I assist you today?",
    "hi": "Hi there! Welcome to our support chat.",
    "password": "Users cannot change their password or any other account information here. Please contact the administrator.",
    "help": "I'm here to help! You can ask about our hours, services, or contact info.",
    "hours": "Our support team is available from 9 AM to 5 PM, Monday through Friday.",
    "contact": "You can reach us at admin@dsrl.com or call +40-722-222-222.",
    "price": "For pricing information, please visit our pricing page or contact sales.",
    "thanks": "You're welcome! Let me know if you need anything else.",
    "bye": "Goodbye! Have a great day!"
}


def process_message_rules(content: str) -> Optional[str]:
    
    """Check if message matches any rules and return response."""
    content_lower = content.lower()
    for keyword, response in RULES.items():
        if keyword in content_lower:
            return response
    return None


def add_message(user_id: str, content: str, sender_type: SenderType, sender_name: str = None) -> dict:
    """Add a message to the store and return it."""
    if user_id not in message_store:
        message_store[user_id] = []
    
    # Messages are marked as read by the sender
    message = {
        "id": str(uuid.uuid4()),
        "user_id": user_id,
        "content": content,
        "sender_type": sender_type.value,
        "sender_name": sender_name,
        "timestamp": datetime.utcnow().isoformat(),
        "read_by_user": sender_type == SenderType.USER,
        "read_by_admin": sender_type == SenderType.ADMIN
    }
    message_store[user_id].append(message)
    return message


@router.get("/messages/{user_id}")
async def get_chat_history(user_id: str):
    """Get chat history for a specific user."""
    messages = get_messages(user_id)
    return {"user_id": user_id, "messages": messages}


@router.get("/sessions")
async def get_active_sessions():
    """Get all chat sessions with messages (for admin overview)."""
    sessions = []
    for user_id, messages in message_store.items():
        if messages:
            sessions.append({
                "user_id": user_id,
                "message_count": len(messages),
                "last_message": messages[-1] if messages else None
            })
    return {"sessions": sessions}


@router.post("/mark-read/{user_id}")
async def mark_messages_read(user_id: str, role: str = Query(...)):
    """Mark all messages as read for a specific role."""
    messages = message_store.get(user_id, [])
    for msg in messages:
        if role == "admin":
            msg["read_by_admin"] = True
        elif role == "user":
            msg["read_by_user"] = True
    return {"marked_read": len(messages)}


@router.get("/unread-count/{user_id}")
async def get_unread_count(user_id: str, role: str = Query(...)):
    """Get unread message count for a specific user and role."""
    messages = message_store.get(user_id, [])
    if role == "admin":
        count = sum(1 for msg in messages if not msg.get("read_by_admin", False))
    else:
        count = sum(1 for msg in messages if not msg.get("read_by_user", False))
    return {"unread_count": count}


@router.websocket("/notifications")
async def notification_websocket(
    websocket: WebSocket,
    token: str = Query(...)
):
    """
    WebSocket endpoint for real-time unread notifications (admin only).
    Receives updates when any user sends a message.
    """
    try:
        payload = decode_token(token)
        token_role = payload.get("role", "CLIENT")
    except HTTPException:
        await websocket.close(code=4001)
        return
    
    if token_role != "ADMIN":
        await websocket.close(code=4003)
        return
    
    await manager.connect_admin_notifications(websocket)
    
    try:
        # Send initial unread counts for all users
        initial_counts = {}
        for user_id, messages in message_store.items():
            initial_counts[user_id] = sum(1 for m in messages if not m.get("read_by_admin", False))
        await websocket.send_text(json.dumps({
            "type": "initial_counts",
            "counts": initial_counts
        }))
        
        # Keep connection alive
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect_admin_notifications(websocket)
    except Exception:
        manager.disconnect_admin_notifications(websocket)


@router.websocket("/alerts/{user_id}")
async def alerts_websocket(
    websocket: WebSocket,
    user_id: str,
    token: str = Query(...)
):
    """
    WebSocket endpoint for real-time device alerts (overconsumption, etc.).
    Clients subscribe to this endpoint to receive alerts for their devices.
    """
    try:
        payload = decode_token(token)
    except HTTPException:
        await websocket.close(code=4001)
        return
    
    await manager.connect_alert(websocket, user_id)
    logger.info(f"User {user_id} connected to alerts WebSocket")
    
    try:
        # Send initial connection confirmation
        await websocket.send_text(json.dumps({
            "type": "connected",
            "message": "Connected to alerts stream"
        }))
        
        # Keep connection alive - alerts are pushed by the consumer
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect_alert(websocket, user_id)
        logger.info(f"User {user_id} disconnected from alerts WebSocket")
    except Exception as e:
        logger.error(f"Alerts WebSocket error for user {user_id}: {e}")
        manager.disconnect_alert(websocket, user_id)


@router.websocket("/user-notifications/{user_id}")
async def user_notification_websocket(
    websocket: WebSocket,
    user_id: str,
    token: str = Query(...)
):
    """
    WebSocket endpoint for real-time unread notifications for a specific user.
    Receives updates when admin sends a message.
    """
    try:
        payload = decode_token(token)
    except HTTPException:
        await websocket.close(code=4001)
        return
    
    await manager.connect_user_notifications(websocket, user_id)
    
    try:
        # Send initial unread count
        messages = message_store.get(user_id, [])
        initial_count = sum(1 for m in messages if not m.get("read_by_user", False))
        await websocket.send_text(json.dumps({
            "type": "initial_count",
            "unread_count": initial_count
        }))
        
        # Keep connection alive
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect_user_notifications(websocket, user_id)
    except Exception:
        manager.disconnect_user_notifications(websocket, user_id)

@router.websocket("/ws/{user_id}")
async def websocket_endpoint(
    websocket: WebSocket,
    user_id: str,
    token: str = Query(...),
    role: str = Query(default="user")
):
    """
    WebSocket endpoint for real-time chat.
    
    Args:
        user_id: The user ID for the chat session
        token: JWT token for authentication
        role: 'user' or 'admin' - determines connection type
    """
    # Validate token
    try:
        payload = decode_token(token)
        token_role = payload.get("role", "CLIENT")
        sender_name = payload.get("sub", "Unknown")
    except HTTPException:
        await websocket.close(code=4001)
        return
    
    # Connect based on role
    is_admin = role == "admin" or token_role == "ADMIN"
    
    if is_admin:
        await manager.connect_admin(websocket, user_id)
    else:
        await manager.connect_user(websocket, user_id)
    
    try:
        # Send existing messages on connect
        existing_messages = get_messages(user_id)
        await websocket.send_text(json.dumps({
            "type": "history",
            "messages": existing_messages
        }, default=str))
        
        # Listen for new messages
        while True:
            data = await websocket.receive_text()
            print(f"DEBUG: Received WebSocket data: {data}", flush=True)
            message_data = json.loads(data)
            
            # Determine sender type
            sender_type = SenderType.ADMIN if is_admin else SenderType.USER
            
            print(f"DEBUG: Sender type: {sender_type}", flush=True)

            # Store and broadcast the message
            message = add_message(
                user_id=user_id,
                content=message_data.get("content", ""),
                sender_type=sender_type,
                sender_name=sender_name
            )
            print("DEBUG: Message added to store", flush=True)
            
            # Broadcast to all participants in this chat
            await manager.broadcast_to_chat(user_id, {
                "type": "message",
                "message": message
            })
            print("DEBUG: Message broadcasted", flush=True)
            
            # Calculate and broadcast unread counts
            messages = get_messages(user_id)
            user_unread = sum(1 for m in messages if not m.get("read_by_user", False))
            admin_unread = sum(1 for m in messages if not m.get("read_by_admin", False))
            
            # Send unread update to the other party
            if is_admin:
                # Admin sent message, notify user
                print("DEBUG: Notifying user of unread", flush=True)
                await manager.send_to_user(user_id, {
                    "type": "unread_update",
                    "unread_count": user_unread
                })
                # Also notify via user notification connections
                await manager.notify_user_new_message(user_id, user_unread)
            else:
                # User sent message, notify admins watching this chat
                print("DEBUG: Notifying admins of unread", flush=True)
                await manager.send_to_admins(user_id, {
                    "type": "unread_update", 
                    "user_id": user_id,
                    "unread_count": admin_unread
                })
            # Also notify via admin notification connections
            await manager.notify_admins_new_message(user_id, admin_unread)

            # Rule-Based Response Logic
            if not is_admin:
                # Check for rule matches
                response_content = process_message_rules(message_data.get("content", ""))
                
                if not response_content:
                     print("DEBUG: No rule match, calling AI service...", flush=True)
                     try:
                         response_content = await asyncio.to_thread(
                             AIService.get_response, 
                             message_data.get("content", "")
                         )
                         print(f"DEBUG: AI response: {response_content}", flush=True)
                     except Exception as e:
                         print(f"DEBUG: AI service failed: {e}", flush=True)
                         response_content = None

                if response_content:
                    # Create and save BOT message
                    bot_message = add_message(
                        user_id=user_id,
                        content=response_content,
                        sender_type=SenderType.BOT,
                        sender_name="Support Bot"
                    )
                    
                    # Broadcast BOT message
                    await manager.broadcast_to_chat(user_id, {
                        "type": "message",
                        "message": bot_message
                    })
                    
                    # Calculate unread counts again (Bot message counts as "admin side" read for user?? 
                    # Actually typically bot messages are considered unread by user until opened)
                    # For simplicity, treat bot message as unread for USER
                    messages = get_messages(user_id)
                    user_unread = sum(1 for m in messages if not m.get("read_by_user", False))
                    
                    # Notify user of new unread message (from Bot)
                    await manager.send_to_user(user_id, {
                        "type": "unread_update",
                        "unread_count": user_unread
                    })
                    await manager.notify_user_new_message(user_id, user_unread)
            
    except WebSocketDisconnect:
        if is_admin:
            manager.disconnect_admin(websocket, user_id)
        else:
            manager.disconnect_user(websocket, user_id)
    except Exception as e:
        print(f"WebSocket error: {e}")
        if is_admin:
            manager.disconnect_admin(websocket, user_id)
        else:
            manager.disconnect_user(websocket, user_id)
