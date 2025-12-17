import React, { useRef, useEffect } from 'react';
import {
    Dialog,
    DialogTitle,
    DialogContent,
    DialogActions,
    Button,
    Box,
    Typography,
    Paper,
    IconButton,
} from '@mui/material';
import { Close, Warning } from '@mui/icons-material';

function NotificationModal({ open, onClose, alerts = [], active }) {
    const messagesEndRef = useRef(null);

    const scrollToBottom = () => {
        messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
    };

    useEffect(() => {
        if (open) {
            scrollToBottom();
        }
    }, [open, alerts]);

    const formatTime = (timestamp) => {
        try {
            return new Date(timestamp).toLocaleString();
        } catch (e) {
            return timestamp;
        }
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
                <Typography variant="h6" display="flex" alignItems="center" gap={1}>
                    <Warning color="error" /> Alerts
                </Typography>
                <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                    <Box
                        sx={{
                            width: 10,
                            height: 10,
                            borderRadius: '50%',
                            backgroundColor: active ? 'green' : 'red',
                        }}
                    />
                    <IconButton onClick={onClose} size="small">
                        <Close />
                    </IconButton>
                </Box>
            </DialogTitle>

            <DialogContent sx={{ flex: 1, overflow: 'auto', p: 2, bgcolor: '#fff5f5' }}>
                <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2 }}>
                    {alerts.length === 0 ? (
                        <Typography color="textSecondary" textAlign="center" sx={{ mt: 4 }}>
                            No alerts yet.
                        </Typography>
                    ) : (
                        alerts.map((alert, index) => (
                            <Paper
                                key={alert.id || index}
                                elevation={2}
                                sx={{
                                    p: 2,
                                    borderLeft: '5px solid #d32f2f',
                                    bgcolor: 'white'
                                }}
                            >
                                <Typography variant="subtitle2" color="error" fontWeight="bold">
                                    {alert.alert_type || "Alert"}
                                </Typography>
                                <Typography variant="body1" sx={{ mt: 1, mb: 1 }}>
                                    {alert.message}
                                </Typography>
                                <Box sx={{ display: 'flex', justifyContent: 'space-between', mt: 1 }}>
                                    <Typography variant="caption" color="textSecondary">
                                        Device: {alert.device_id}
                                    </Typography>
                                    <Typography variant="caption" color="textSecondary">
                                        {formatTime(alert.timestamp)}
                                    </Typography>
                                </Box>
                                {alert.current_value && alert.threshold && (
                                    <Typography variant="caption" display="block" sx={{ mt: 0.5 }}>
                                        Value: <strong>{alert.current_value.toFixed(2)}</strong> / Limit: {alert.threshold}
                                    </Typography>
                                )}
                            </Paper>
                        ))
                    )}
                    <div ref={messagesEndRef} />
                </Box>
            </DialogContent>

            <DialogActions sx={{ p: 2 }}>
                <Button onClick={onClose}>Close</Button>
            </DialogActions>
        </Dialog>
    );
}

export default NotificationModal;
