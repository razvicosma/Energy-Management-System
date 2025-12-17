import React, { useState, useEffect, useRef, useCallback } from 'react';
import { IconButton, Badge } from '@mui/material';
import { Notifications } from '@mui/icons-material';
import { jwtDecode } from 'jwt-decode';
import NotificationModal from './NotificationModal';

function UserNotificationsButton() {
    const [open, setOpen] = useState(false);
    const [userId, setUserId] = useState(null);
    const [alerts, setAlerts] = useState([]);
    const [unreadCount, setUnreadCount] = useState(0);
    const [connected, setConnected] = useState(false);
    const wsRef = useRef(null);

    const checkToken = useCallback(() => {
        const token = localStorage.getItem('token');
        if (token) {
            try {
                const decoded = jwtDecode(token);
                // Alerts might be relevant for both users and admins if they own devices
                // But specifically for this request, it's for "users"
                // Prioritize UUID fields (user_id, id) over 'sub' (which might be username)
                setUserId(decoded.user_id || decoded.id || decoded.sub);
            } catch (e) {
                console.error('Error decoding token:', e);
                setUserId(null);
            }
        } else {
            setUserId(null);
        }
    }, []);

    useEffect(() => {
        checkToken();
        const handleStorageChange = (e) => {
            if (e.key === 'token') checkToken();
        };
        window.addEventListener('storage', handleStorageChange);
        const interval = setInterval(checkToken, 1000);
        return () => {
            window.removeEventListener('storage', handleStorageChange);
            clearInterval(interval);
        };
    }, [checkToken]);

    useEffect(() => {
        if (!userId) return;
        const token = localStorage.getItem('token');
        if (!token) return;

        const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
        // Connect to the specific alerts endpoint using the correct path from chat_router
        const wsUrl = `${protocol}//${window.location.host}/chat/chat/alerts/${userId}?token=${token}`;

        const ws = new WebSocket(wsUrl);
        wsRef.current = ws;

        ws.onopen = () => {
            console.log('Alerts WebSocket connected');
            setConnected(true);
        };

        ws.onmessage = (event) => {
            try {
                const data = JSON.parse(event.data);
                if (data.type === 'alert') {
                    // Add new alert to list
                    setAlerts(prev => [data.alert, ...prev]);
                    setUnreadCount(prev => prev + 1);

                    // Optional: Browser notification
                    if (Notification.permission === "granted") {
                        new Notification(`Alert from ${data.alert.device_id}`, {
                            body: data.alert.message
                        });
                    }
                } else if (data.type === 'connected') {
                    console.log(data.message);
                }
            } catch (e) {
                console.error("Error parsing alert message:", e);
            }
        };

        ws.onclose = () => {
            console.log('Alerts WebSocket disconnected');
            setConnected(false);
        };

        ws.onerror = (error) => {
            console.error('Alerts WebSocket error:', error);
        };

        return () => {
            if (ws.readyState === WebSocket.OPEN) {
                ws.close();
            }
        };
    }, [userId]);

    // Request notification permission on mount
    useEffect(() => {
        if ("Notification" in window && Notification.permission !== "granted") {
            Notification.requestPermission();
        }
    }, []);

    const handleOpen = () => {
        setOpen(true);
        setUnreadCount(0); // Mark as "seen" when opening the modal
    };

    if (!userId) return null;

    return (
        <>
            <Badge
                badgeContent={unreadCount}
                color="error"
                invisible={!unreadCount}
                overlap="circular"
                sx={{
                    '& .MuiBadge-badge': {
                        fontSize: '0.75rem',
                        minWidth: '16px',
                        height: '16px',
                        padding: '0 4px',
                    },
                    marginRight: 2
                }}
            >
                <IconButton
                    color="inherit"
                    aria-label="alerts"
                    onClick={handleOpen}
                >
                    <Notifications />
                </IconButton>
            </Badge>

            <NotificationModal
                open={open}
                onClose={() => setOpen(false)}
                alerts={alerts}
                active={connected}
            />
        </>
    );
}

export default UserNotificationsButton;
