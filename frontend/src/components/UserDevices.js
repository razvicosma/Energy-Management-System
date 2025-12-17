import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { getPersonByName, getDevices } from '../services/api';
import {
  Container,
  Typography,
  CircularProgress,
  Alert,
  Box,
  Grid,
  Card,
  CardContent,
  CardHeader,
  Avatar,
  Button,
} from '@mui/material';
import DeveloperBoardIcon from '@mui/icons-material/DeveloperBoard';
import ShowChartIcon from '@mui/icons-material/ShowChart';

function UserDevices() {
  const navigate = useNavigate();
  const [devices, setDevices] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const fetchDevices = async () => {
    try {
      const token = localStorage.getItem('token');
      const username = localStorage.getItem('username');

      if (!token || !username) {
        setError('User not logged in. Please log in again.');
        setLoading(false);
        return;
      }

      // Fetch user details to get ID
      const personResponse = await getPersonByName(username, token);
      const currentUserId = personResponse.data.id;

      // Fetch ALL devices (AdminDashboard style) and filter
      const devicesResponse = await getDevices(token);
      console.log('All Devices Response:', devicesResponse);
      const allDevices = devicesResponse.data;

      if (Array.isArray(allDevices)) {
        const userDevices = allDevices.filter(device => device.owner_id === currentUserId);
        setDevices(userDevices);
      } else {
        console.error('Expected array of devices, got:', allDevices);
        setDevices([]);
        setError('Invalid data received from server.');
      }
    } catch (err) {
      setError('Failed to fetch devices.');
      console.error('Error fetching devices:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchDevices();
  }, []);

  if (loading) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', mt: 4 }}>
        <CircularProgress />
      </Box>
    );
  }

  if (error) {
    return <Alert severity="error">{error}</Alert>;
  }

  return (
    <Container>
      <Box display="flex" justifyContent="space-between" alignItems="center" mb={3}>
        <Typography variant="h4" gutterBottom>
          My Devices
        </Typography>
      </Box>

      {devices.length > 0 ? (
        <Grid container spacing={3}>
          {devices.map((device) => (
            <Grid item xs={12} sm={6} md={4} key={device.id}>
              <Card>
                <CardHeader
                  avatar={
                    <Avatar sx={{ bgcolor: 'primary.main' }}>
                      <DeveloperBoardIcon />
                    </Avatar>
                  }
                  title={
                    <Typography variant="h6" component="div">
                      {device.name}
                    </Typography>
                  }
                />
                <CardContent>
                  <Typography variant="body2" color="text.secondary">
                    Max Consumption: {device.max_consumption} W
                  </Typography>
                  <Box sx={{ mt: 2 }}>
                    <Button
                      variant="contained"
                      color="primary"
                      startIcon={<ShowChartIcon />}
                      onClick={() => navigate(`/consumption/${device.id}`)}
                    >
                      View Consumption
                    </Button>
                  </Box>
                </CardContent>
              </Card>
            </Grid>
          ))}
        </Grid>
      ) : (
        <Typography variant="subtitle1" sx={{ mt: 3 }}>
          You have no devices.
        </Typography>
      )}
    </Container>
  );
}

export default UserDevices;
