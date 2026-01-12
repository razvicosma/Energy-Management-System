import React from 'react';
import { AppBar, Toolbar, Typography, Button, Box, IconButton } from '@mui/material';
import { Link, useNavigate } from 'react-router-dom';
import HomeIcon from '@mui/icons-material/Home';
import AdminPanelSettingsIcon from '@mui/icons-material/AdminPanelSettings';

import UserNotificationsButton from './UserNotificationsButton';
import UserChatButton from './UserChatButton';

function Header() {
  const navigate = useNavigate();
  const token = localStorage.getItem('token');
  const role = localStorage.getItem('role');

  const handleLogout = () => {
    localStorage.removeItem('token');
    localStorage.removeItem('role');
    localStorage.removeItem('username');
    navigate('/login');
  };

  return (
    <AppBar position="static">
      <Toolbar>
        <Typography variant="h6" component="div" sx={{ flexGrow: 1 }}>
          <Link to={token ? "/home" : "/"} style={{ textDecoration: 'none', color: 'inherit' }}>
            Device Manager
          </Link>
        </Typography>

        {token && (
          <IconButton component={Link} to="/home" color="inherit">
            <HomeIcon />
          </IconButton>
        )}

        {role === 'ADMIN' && (
          <IconButton component={Link} to="/admin" color="inherit">
            <AdminPanelSettingsIcon />
          </IconButton>
        )}

        {/* Notification button */}
        {token && <UserNotificationsButton />}

        {/* Chat button for non-admin users (handled internally by component) */}
        {token && <UserChatButton />}

        {token ? (
          <Button color="inherit" onClick={handleLogout}>
            Logout
          </Button>
        ) : (
          <Box>
            <Button component={Link} to="/login" color="inherit">
              Login
            </Button>
          </Box>
        )}
      </Toolbar>
    </AppBar>
  );
}

export default Header;
