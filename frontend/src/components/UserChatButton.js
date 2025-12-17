import React, { useState, useEffect, useRef, useCallback } from 'react';
import { IconButton, Badge } from '@mui/material';
import { Chat } from '@mui/icons-material';
import { jwtDecode } from 'jwt-decode';
import ChatModal from './ChatModal';
import { getUnreadCount } from '../services/api';

function UserChatButton() {
    const [open, setOpen] = useState(false);
    const [userId, setUserId] = useState(null);
    const [userName, setUserName] = useState(null);
    const [unreadCount, setUnreadCount] = useState(0);
    const wsRef = useRef(null);

    const checkToken = useCallback(() => {
        const token = localStorage.getItem('token');
        if (token) {
            try {
                const decoded = jwtDecode(token);
                // Don't show for ADMIN users - they use the dashboard chat
                if (decoded.role === 'ADMIN') {
                    setUserId(null);
                    return;
                }
                // User ID might be in different fields depending on token structure
                setUserId(decoded.sub || decoded.id);
                setUserName(decoded.sub || decoded.name || 'User');
            } catch (e) {
                console.error('Error decoding token:', e);
                setUserId(null);
            }
        } else {
            setUserId(null);
        }
    }, []);

    // Check token on mount and listen for storage changes
    useEffect(() => {
        checkToken();

        // Listen for storage events (login/logout from other tabs or programmatic changes)
        const handleStorageChange = (e) => {
            if (e.key === 'token') {
                checkToken();
            }
        };
        window.addEventListener('storage', handleStorageChange);

        // Also check periodically for same-tab changes (localStorage doesn't fire events in same tab)
        const interval = setInterval(checkToken, 1000);

        return () => {
            window.removeEventListener('storage', handleStorageChange);
            clearInterval(interval);
        };
    }, [checkToken]);

    // Initial fetch + WebSocket for real-time unread updates
    useEffect(() => {
        if (!userId) return;
        const token = localStorage.getItem('token');
        if (!token) return;

        // Initial fetch to get current count
        getUnreadCount(userId, 'user', token)
            .then(response => setUnreadCount(response.data.unread_count || 0))
            .catch(console.error);

        // WebSocket for real-time updates
        const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
        const wsUrl = `${protocol}//${window.location.host}/chat/chat/user-notifications/${userId}?token=${token}`;

        const ws = new WebSocket(wsUrl);
        wsRef.current = ws;

        ws.onopen = () => {
            console.log('User notification WebSocket connected');
        };

        ws.onmessage = (event) => {
            const data = JSON.parse(event.data);
            if (data.type === 'initial_count' || data.type === 'unread_update') {
                setUnreadCount(data.unread_count);
            }
        };

        ws.onerror = (error) => {
            console.error('User notification WebSocket error:', error);
        };

        return () => {
            if (ws.readyState === WebSocket.OPEN) {
                ws.close();
            }
        };
    }, [userId]);

    const handleMarkRead = () => {
        setUnreadCount(0);
    };

    const handleUnreadUpdate = (uid, count) => {
        if (uid === userId) {
            setUnreadCount(count);
        }
    };

    if (!userId) return null;

    const displayCount = unreadCount > 9 ? '9+' : unreadCount;

    return (
        <>
            <Badge
                badgeContent={displayCount}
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
                    aria-label="chat"
                    onClick={() => setOpen(true)}
                >
                    <Chat />
                </IconButton>
            </Badge>

            <ChatModal
                open={open}
                onClose={() => setOpen(false)}
                userId={userId}
                userName="Support"
                isAdmin={false}
                onMarkRead={handleMarkRead}
                onUnreadUpdate={handleUnreadUpdate}
            />
        </>
    );
}

export default UserChatButton;
