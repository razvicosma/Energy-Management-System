import React, { useState, useEffect, useRef } from 'react';
import {
    Dialog,
    DialogTitle,
    DialogContent,
    DialogActions,
    TextField,
    Button,
    Box,
    Typography,
    Paper,
    IconButton,
    CircularProgress,
} from '@mui/material';
import { Send, Close } from '@mui/icons-material';
import { markMessagesRead } from '../services/api';

function ChatModal({ open, onClose, userId, userName, isAdmin = false, onMarkRead, onUnreadUpdate }) {
    const [messages, setMessages] = useState([]);
    const [newMessage, setNewMessage] = useState('');
    const [connected, setConnected] = useState(false);
    const [loading, setLoading] = useState(true);
    const wsRef = useRef(null);
    const messagesEndRef = useRef(null);

    const scrollToBottom = () => {
        messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
    };

    useEffect(() => {
        scrollToBottom();
    }, [messages]);

    useEffect(() => {
        if (!open || !userId) return;

        const token = localStorage.getItem('token');
        if (!token) return;

        // Determine WebSocket URL
        const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
        const role = isAdmin ? 'admin' : 'user';
        const wsUrl = `${protocol}//${window.location.host}/chat/chat/ws/${userId}?token=${token}&role=${role}`;

        const ws = new WebSocket(wsUrl);
        wsRef.current = ws;

        ws.onopen = () => {
            setConnected(true);
            setLoading(false);
            // Mark messages as read when chat opens
            const role = isAdmin ? 'admin' : 'user';
            markMessagesRead(userId, role, token).then(() => {
                if (onMarkRead) onMarkRead();
            }).catch(console.error);
        };

        ws.onmessage = (event) => {
            const data = JSON.parse(event.data);
            if (data.type === 'history') {
                setMessages(data.messages || []);
            } else if (data.type === 'message') {
                setMessages((prev) => [...prev, data.message]);
            } else if (data.type === 'unread_update' && onUnreadUpdate) {
                onUnreadUpdate(data.user_id || userId, data.unread_count);
            }
        };

        ws.onclose = () => {
            setConnected(false);
        };

        ws.onerror = (error) => {
            console.error('WebSocket error:', error);
            setLoading(false);
        };

        return () => {
            if (ws.readyState === WebSocket.OPEN) {
                ws.close();
            }
        };
    }, [open, userId, isAdmin]);

    const handleSendMessage = () => {
        if (!newMessage.trim() || !wsRef.current || wsRef.current.readyState !== WebSocket.OPEN) {
            return;
        }

        wsRef.current.send(JSON.stringify({ content: newMessage }));
        setNewMessage('');
    };

    const handleKeyPress = (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            handleSendMessage();
        }
    };

    const formatTime = (timestamp) => {
        return new Date(timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
    };

    return (
        <Dialog
            open={open}
            onClose={onClose}
            maxWidth="sm"
            fullWidth
            PaperProps={{
                sx: { height: '70vh', display: 'flex', flexDirection: 'column' }
            }}
        >
            <DialogTitle sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <Typography variant="h6">
                    Chat {userName ? `with ${userName}` : ''}
                </Typography>
                <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                    <Box
                        sx={{
                            width: 10,
                            height: 10,
                            borderRadius: '50%',
                            backgroundColor: connected ? 'green' : 'red',
                        }}
                    />
                    <IconButton onClick={onClose} size="small">
                        <Close />
                    </IconButton>
                </Box>
            </DialogTitle>

            <DialogContent sx={{ flex: 1, overflow: 'auto', p: 2 }}>
                {loading ? (
                    <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '100%' }}>
                        <CircularProgress />
                    </Box>
                ) : (
                    <Box sx={{ display: 'flex', flexDirection: 'column', gap: 1 }}>
                        {messages.length === 0 ? (
                            <Typography color="textSecondary" textAlign="center" sx={{ mt: 4 }}>
                                No messages yet. Start the conversation!
                            </Typography>
                        ) : (
                            messages.map((msg, index) => {
                                const isBot = msg.sender_type === 'bot';
                                const isOwnMessage = isAdmin
                                    ? msg.sender_type === 'admin'
                                    : msg.sender_type === 'user';

                                // Bot messages align left (with user/admin messages they received)
                                // But have different styling

                                return (
                                    <Box
                                        key={msg.id || index}
                                        sx={{
                                            display: 'flex',
                                            justifyContent: isOwnMessage ? 'flex-end' : 'flex-start',
                                        }}
                                    >
                                        <Paper
                                            elevation={1}
                                            sx={{
                                                p: 1.5,
                                                maxWidth: '70%',
                                                backgroundColor: isOwnMessage
                                                    ? 'primary.main'
                                                    : isBot
                                                        ? '#e3f2fd' // Light blue for bot
                                                        : 'grey.100',
                                                color: isOwnMessage
                                                    ? 'white'
                                                    : isBot
                                                        ? 'primary.dark'
                                                        : 'text.primary',
                                                borderRadius: 2,
                                                border: isBot ? '1px solid #90caf9' : 'none',
                                            }}
                                        >
                                            <Typography variant="caption" sx={{ fontWeight: 'bold', display: 'block', mb: 0.5 }}>
                                                {isBot ? "🤖 " + msg.sender_name : (msg.sender_name || (isOwnMessage ? "Me" : "User"))}
                                            </Typography>
                                            <Typography variant="body2">{msg.content}</Typography>
                                            <Typography
                                                variant="caption"
                                                sx={{
                                                    display: 'block',
                                                    textAlign: 'right',
                                                    mt: 0.5,
                                                    opacity: 0.7
                                                }}
                                            >
                                                {formatTime(msg.timestamp)}
                                            </Typography>
                                        </Paper>
                                    </Box>
                                );
                            })
                        )}
                        <div ref={messagesEndRef} />
                    </Box>
                )}
            </DialogContent>

            <DialogActions sx={{ p: 2, gap: 1 }}>
                <TextField
                    fullWidth
                    placeholder="Type a message..."
                    value={newMessage}
                    onChange={(e) => setNewMessage(e.target.value)}
                    onKeyPress={handleKeyPress}
                    disabled={!connected}
                    size="small"
                    autoFocus
                />
                <Button
                    variant="contained"
                    onClick={handleSendMessage}
                    disabled={!connected || !newMessage.trim()}
                    sx={{ minWidth: 'auto', px: 2 }}
                >
                    <Send />
                </Button>
            </DialogActions>
        </Dialog>
    );
}

export default ChatModal;
