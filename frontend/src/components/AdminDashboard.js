import React, { useState, useEffect } from 'react';
import {
  getUsers,
  getDevices,
  updateUser,
  deleteUser,
  updateDevice,
  deleteDevice,
  deleteAuthUser,
  deleteDevicesByOwner,
  createPerson,
  createDevice,
  getPersonById,
  getAuthUser,
  updateAuthUserRole
} from '../services/api';
import {
  Container,
  Typography,
  List,
  ListItemText,
  ListItemButton,
  Collapse,
  CircularProgress,
  Alert,
  Divider,
  Box,
  Grid,
  Card,
  CardContent,
  CardHeader,
  Avatar,
  IconButton,
  Modal,
  TextField,
  Button,
  Badge,
} from '@mui/material';
import { ExpandLess, ExpandMore, Edit, Delete, Add, Chat } from '@mui/icons-material';
import DeveloperBoardIcon from '@mui/icons-material/DeveloperBoard';
import {
  FormControl,
  InputLabel,
  MenuItem,
  Select,
} from '@mui/material';
import ChatModal from './ChatModal';

function AdminDashboard() {
  const [users, setUsers] = useState([]);
  const [devices, setDevices] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [openUserId, setOpenUserId] = useState(null);

  const [editingUser, setEditingUser] = useState(null);
  const [editingDevice, setEditingDevice] = useState(null);
  const [isUserModalOpen, setUserModalOpen] = useState(false);
  const [isDeviceModalOpen, setDeviceModalOpen] = useState(false);
  const [errorMessage, setErrorMessage] = useState('');
  const [isErrorModalOpen, setErrorModalOpen] = useState(false);

  const [isAddUserModalOpen, setAddUserModalOpen] = useState(false);
  const [newUserData, setNewUserData] = useState({
    username: '',
    password: '',
    email: '',
    age: '',
    role: 'CLIENT',
  });

  const [isAddDeviceModalOpen, setAddDeviceModalOpen] = useState(false);
  const [newDeviceData, setNewDeviceData] = useState({
    name: '',
    max_consumption: '',
    owner_id: '',
  });

  const [isChatModalOpen, setChatModalOpen] = useState(false);
  const [chatUser, setChatUser] = useState(null);
  const [unreadCounts, setUnreadCounts] = useState({});

  const handleCreateUser = async () => {
    try {
      const token = localStorage.getItem('token');
      const personData = {
        name: newUserData.username,
        email: newUserData.email,
        age: parseInt(newUserData.age, 10),
        password: newUserData.password,
        role: newUserData.role,
      };
      await createPerson(personData, token);
      setAddUserModalOpen(false);
      // Refresh users
      const usersResponse = await getUsers(token);
      setUsers(usersResponse.data);
    } catch (err) {
      if (err.response && err.response.status === 422) {
        setErrorMessage('Invalid data');
        setErrorModalOpen(true);
      } else {
        setError('Failed to create user.');
      }
    }
  };

  const handleCreateDevice = async () => {
    try {
      const token = localStorage.getItem('token');
      await createDevice(newDeviceData, token);
      setAddDeviceModalOpen(false);
      // Refresh devices
      const devicesResponse = await getDevices(token);
      setDevices(devicesResponse.data);
    } catch (err) {
      if (err.response && err.response.status === 422) {
        setErrorMessage('Invalid data');
        setErrorModalOpen(true);
      } else {
        setError('Failed to create device.');
      }
    }
  };

  const handleEditUser = async (user) => {
    try {
      const token = localStorage.getItem('token');
      const personDetailsResponse = await getPersonById(user.id, token);
      const personDetails = personDetailsResponse.data;

      setEditingUser({
        ...user,
        age: personDetails.age,
      });
      setUserModalOpen(true);
    } catch (err) {
      setError('Failed to fetch user details for editing.');
    }
  };

  const handleDeleteUser = async (userId) => {
    try {
      const token = localStorage.getItem('token');
      await deleteUser(userId, token);
      setUsers(users.filter((user) => user.id !== userId));
      setDevices(devices.filter((device) => device.owner_id !== userId));
    } catch (err) {
      setError('Failed to delete user and related data.');
    }
  };

  const handleEditDevice = (device) => {
    setEditingDevice(device);
    setDeviceModalOpen(true);
  };

  const handleDeleteDevice = async (deviceId) => {
    try {
      const token = localStorage.getItem('token');
      await deleteDevice(deviceId, token);
      setDevices(devices.filter((device) => device.id !== deviceId));
    } catch (err) {
      setError('Failed to delete device.');
    }
  };

  const handleSaveUser = async () => {
    try {
      const token = localStorage.getItem('token');
      const { id, name, email, age } = editingUser;
      const updatedUserData = { name, email, age: parseInt(age, 10) };
      await updateUser(id, updatedUserData, token);

      const updatedUsers = users.map((user) =>
        user.id === id ? { ...user, ...updatedUserData } : user
      );
      setUsers(updatedUsers);

      setUserModalOpen(false);
      setEditingUser(null);
    } catch (err) {
      if (err.response && err.response.status === 422) {
        setErrorMessage('Invalid data');
        setErrorModalOpen(true);
      } else {
        setError('Failed to save user.');
      }
    }
  };

  const handleSaveDevice = async () => {
    try {
      const token = localStorage.getItem('token');
      await updateDevice(editingDevice.id, editingDevice, token);
      setDevices(
        devices.map((device) =>
          device.id === editingDevice.id ? editingDevice : device
        )
      );
      setDeviceModalOpen(false);
      setEditingDevice(null);
    } catch (err) {
      if (err.response && err.response.status === 422) {
        setErrorMessage('Invalid data');
        setErrorModalOpen(true);
      } else {
        setError('Failed to save device.');
      }
    }
  };

  useEffect(() => {
    const fetchData = async () => {
      try {
        const token = localStorage.getItem('token');
        if (!token) {
          setError('No token found. Please log in again.');
          setLoading(false);
          return;
        }

        const [usersResponse, devicesResponse] = await Promise.all([
          getUsers(token),
          getDevices(token),
        ]);

        setUsers(usersResponse.data);
        setDevices(devicesResponse.data);
      } catch (err) {
        setError('Failed to fetch data.');
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, []);

  // WebSocket for real-time unread count updates
  useEffect(() => {
    const token = localStorage.getItem('token');
    if (!token || users.length === 0) return;

    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const wsUrl = `${protocol}//${window.location.host}/chat/chat/notifications?token=${token}`;

    const ws = new WebSocket(wsUrl);

    ws.onmessage = (event) => {
      const data = JSON.parse(event.data);
      if (data.type === 'initial_counts') {
        // Map user names to user IDs for the counts
        const counts = {};
        users.forEach(user => {
          counts[user.id] = data.counts[user.name] || 0;
        });
        setUnreadCounts(counts);
      } else if (data.type === 'unread_update') {
        // Find user by name and update their count
        const user = users.find(u => u.name === data.user_id);
        if (user) {
          setUnreadCounts(prev => ({ ...prev, [user.id]: data.unread_count }));
        }
      }
    };

    return () => {
      if (ws.readyState === WebSocket.OPEN) {
        ws.close();
      }
    };
  }, [users]);

  const handleClick = (userId) => {
    setOpenUserId(openUserId === userId ? null : userId);
  };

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
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
        <Typography variant="h4" gutterBottom>
          Admin Dashboard
        </Typography>
        <Button
          variant="contained"
          startIcon={<Add />}
          onClick={() => setAddUserModalOpen(true)}
        >
          Add User
        </Button>
      </Box>
      <List sx={{ bgcolor: 'background.paper' }}>
        {users.map((user) => {
          const userDevices = devices.filter(
            (device) => device.owner_id === user.id
          );
          return (
            <React.Fragment key={user.id}>
              <ListItemButton>
                <ListItemText
                  primary={user.name}
                  secondary={user.email}
                  onClick={() => handleClick(user.id)}
                />
                <IconButton onClick={() => handleEditUser(user)}>
                  <Edit />
                </IconButton>
                <IconButton onClick={() => handleDeleteUser(user.id)}>
                  <Delete />
                </IconButton>
                <IconButton
                  onClick={() => {
                    setChatUser(user);
                    setChatModalOpen(true);
                  }}
                  color="primary"
                  title="Open Chat"
                >
                  <Badge
                    badgeContent={unreadCounts[user.id] > 9 ? '9+' : unreadCounts[user.id] || 0}
                    color="error"
                    invisible={!unreadCounts[user.id]}
                  >
                    <Chat />
                  </Badge>
                </IconButton>
                <IconButton
                  onClick={() => {
                    setNewDeviceData({ ...newDeviceData, owner_id: user.id });
                    setAddDeviceModalOpen(true);
                  }}
                >
                  <Add />
                </IconButton>
                {openUserId === user.id ? <ExpandLess /> : <ExpandMore />}
              </ListItemButton>
              <Collapse
                in={openUserId === user.id}
                timeout="auto"
                unmountOnExit
              >
                <Box
                  sx={{
                    p: 2,
                    pl: 4,
                    borderLeft: '1px solid',
                    borderColor: 'divider',
                  }}
                >
                  {userDevices.length > 0 ? (
                    <Grid container spacing={2}>
                      {userDevices.map((device) => (
                        <Grid item xs={12} sm={6} md={4} key={device.id}>
                          <Card>
                            <CardHeader
                              avatar={
                                <Avatar sx={{ bgcolor: 'secondary.main' }}>
                                  <DeveloperBoardIcon />
                                </Avatar>
                              }
                              title={
                                <Typography variant="h6" component="div">
                                  {device.name}
                                </Typography>
                              }
                              action={
                                <>
                                  <IconButton
                                    onClick={() => handleEditDevice(device)}
                                  >
                                    <Edit />
                                  </IconButton>
                                  <IconButton
                                    onClick={() =>
                                      handleDeleteDevice(device.id)
                                    }
                                  >
                                    <Delete />
                                  </IconButton>
                                </>
                              }
                            />
                            <CardContent>
                              <Typography
                                variant="body2"
                                color="text.secondary"
                              >
                                Max Consumption: {device.max_consumption} W
                              </Typography>
                            </CardContent>
                          </Card>
                        </Grid>
                      ))}
                    </Grid>
                  ) : (
                    <Typography variant="body2" color="text.secondary">
                      No devices found for this user.
                    </Typography>
                  )}
                </Box>
              </Collapse>
              <Divider />
            </React.Fragment>
          );
        })}
      </List>
      <Modal
        open={isUserModalOpen}
        onClose={() => setUserModalOpen(false)}
      >
        <Box
          sx={{
            position: 'absolute',
            top: '50%',
            left: '50%',
            transform: 'translate(-50%, -50%)',
            width: 400,
            bgcolor: 'background.paper',
            border: '2px solid #000',
            boxShadow: 24,
            p: 4,
          }}
        >
          {editingUser && (
            <>
              <Typography variant="h6" component="h2">
                Edit User
              </Typography>
              <TextField
                margin="normal"
                required
                fullWidth
                label="Name"
                value={editingUser.name}
                onChange={(e) =>
                  setEditingUser({ ...editingUser, name: e.target.value })
                }
              />
              <TextField
                margin="normal"
                required
                fullWidth
                label="Email"
                value={editingUser.email}
                onChange={(e) =>
                  setEditingUser({ ...editingUser, email: e.target.value })
                }
              />
              <TextField
                margin="normal"
                required
                fullWidth
                label="Age"
                type="number"
                value={editingUser.age}
                onChange={(e) =>
                  setEditingUser({ ...editingUser, age: e.target.value })
                }
              />
              <Button onClick={handleSaveUser} sx={{ mt: 2 }}>
                Save
              </Button>
            </>
          )}
        </Box>
      </Modal>
      <Modal
        open={isDeviceModalOpen}
        onClose={() => setDeviceModalOpen(false)}
      >
        <Box
          sx={{
            position: 'absolute',
            top: '50%',
            left: '50%',
            transform: 'translate(-50%, -50%)',
            width: 400,
            bgcolor: 'background.paper',
            border: '2px solid #000',
            boxShadow: 24,
            p: 4,
          }}
        >
          {editingDevice && (
            <>
              <Typography variant="h6" component="h2">
                Edit Device
              </Typography>
              <TextField
                margin="normal"
                required
                fullWidth
                label="Name"
                value={editingDevice.name}
                onChange={(e) =>
                  setEditingDevice({
                    ...editingDevice,
                    name: e.target.value,
                  })
                }
              />
              <TextField
                margin="normal"
                required
                fullWidth
                label="Max Consumption"
                type="number"
                value={editingDevice.max_consumption}
                onChange={(e) =>
                  setEditingDevice({
                    ...editingDevice,
                    max_consumption: e.target.value,
                  })
                }
              />
              <Button onClick={handleSaveDevice} sx={{ mt: 2 }}>
                Save
              </Button>
            </>
          )}
        </Box>
      </Modal>
      <Modal
        open={isErrorModalOpen}
        onClose={() => setErrorModalOpen(false)}
      >
        <Box
          sx={{
            position: 'absolute',
            top: '50%',
            left: '50%',
            transform: 'translate(-50%, -50%)',
            width: 400,
            bgcolor: 'background.paper',
            border: '2px solid #000',
            boxShadow: 24,
            p: 4,
          }}
        >
          <Typography variant="h6" component="h2">
            Error
          </Typography>
          <Typography sx={{ mt: 2 }}>{errorMessage}</Typography>
          <Button onClick={() => setErrorModalOpen(false)} sx={{ mt: 2 }}>
            Close
          </Button>
        </Box>
      </Modal>
      <Modal
        open={isAddUserModalOpen}
        onClose={() => setAddUserModalOpen(false)}
      >
        <Box
          sx={{
            position: 'absolute',
            top: '50%',
            left: '50%',
            transform: 'translate(-50%, -50%)',
            width: 400,
            bgcolor: 'background.paper',
            border: '2px solid #000',
            boxShadow: 24,
            p: 4,
          }}
        >
          <Typography variant="h6" component="h2">
            Add User
          </Typography>
          <TextField
            margin="normal"
            required
            fullWidth
            label="Username"
            value={newUserData.username}
            onChange={(e) =>
              setNewUserData({ ...newUserData, username: e.target.value })
            }
          />
          <TextField
            margin="normal"
            required
            fullWidth
            label="Password"
            type="password"
            value={newUserData.password}
            onChange={(e) =>
              setNewUserData({ ...newUserData, password: e.target.value })
            }
          />
          <TextField
            margin="normal"
            required
            fullWidth
            label="Email"
            value={newUserData.email}
            onChange={(e) =>
              setNewUserData({ ...newUserData, email: e.target.value })
            }
          />
          <TextField
            margin="normal"
            required
            fullWidth
            label="Age"
            type="number"
            value={newUserData.age}
            onChange={(e) =>
              setNewUserData({ ...newUserData, age: e.target.value })
            }
          />
          <FormControl fullWidth margin="normal">
            <InputLabel>Role</InputLabel>
            <Select
              value={newUserData.role}
              onChange={(e) =>
                setNewUserData({ ...newUserData, role: e.target.value })
              }
            >
              <MenuItem value="CLIENT">User</MenuItem>
              <MenuItem value="ADMIN">Admin</MenuItem>
            </Select>
          </FormControl>
          <Button onClick={handleCreateUser} sx={{ mt: 2 }}>
            Save
          </Button>
        </Box>
      </Modal>
      <Modal
        open={isAddDeviceModalOpen}
        onClose={() => setAddDeviceModalOpen(false)}
      >
        <Box
          sx={{
            position: 'absolute',
            top: '50%',
            left: '50%',
            transform: 'translate(-50%, -50%)',
            width: 400,
            bgcolor: 'background.paper',
            border: '2px solid #000',
            boxShadow: 24,
            p: 4,
          }}
        >
          <Typography variant="h6" component="h2">
            Add Device
          </Typography>
          <TextField
            margin="normal"
            required
            fullWidth
            label="Name"
            value={newDeviceData.name}
            onChange={(e) =>
              setNewDeviceData({ ...newDeviceData, name: e.target.value })
            }
          />
          <TextField
            margin="normal"
            required
            fullWidth
            label="Max Consumption"
            type="number"
            value={newDeviceData.max_consumption}
            onChange={(e) =>
              setNewDeviceData({
                ...newDeviceData,
                max_consumption: e.target.value,
              })
            }
          />
          <Button onClick={handleCreateDevice} sx={{ mt: 2 }}>
            Save
          </Button>
        </Box>
      </Modal>
      <ChatModal
        open={isChatModalOpen}
        onClose={() => {
          setChatModalOpen(false);
          setChatUser(null);
        }}
        userId={chatUser?.name}
        userName={chatUser?.name}
        isAdmin={true}
        onMarkRead={() => {
          if (chatUser) {
            setUnreadCounts(prev => ({ ...prev, [chatUser.id]: 0 }));
          }
        }}
      />
    </Container>
  );
}

export default AdminDashboard;

