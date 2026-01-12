import axios from 'axios';

const apiClient = axios.create({
  baseURL: '/',
});

export const login = (credentials) => {
  return apiClient.post('auth/login', credentials);
};

export const getUsers = (token) => {
  return apiClient.get('/users', {
    headers: {
      Authorization: `Bearer ${token}`,
    },
  });
};

export const getPersonByName = (name, token) => {
  return apiClient.get(`/users/users/by-name/${name}`, {
    headers: {
      Authorization: `Bearer ${token}`,
    },
  });
};

export const getPersonById = (userId, token) => {
  return apiClient.get(`/users/users/${userId}`, {
    headers: {
      Authorization: `Bearer ${token}`,
    },
  });
};

export const getAuthUser = (username, token) => {
  return apiClient.get(`auth/auth/${username}`, {
    headers: {
      Authorization: `Bearer ${token}`,
    },
  });
};

export const updateAuthUserRole = (username, role, token) => {
  return apiClient.put(`auth/auth/${username}`, { role }, {
    headers: {
      Authorization: `Bearer ${token}`,
    },
  });
};

export const createPerson = (personData, token) => {
  return apiClient.post('/users', personData, {
    headers: {
      Authorization: `Bearer ${token}`,
    },
  });
};

export const getDevices = (token) => {
  return apiClient.get('/devices', {
    headers: {
      Authorization: `Bearer ${token}`,
    },
  });
};

export const createDevice = (deviceData, token) => {
  return apiClient.post('/devices', deviceData, {
    headers: {
      Authorization: `Bearer ${token}`,
    },
  });
};

export const updateUser = (userId, userData, token) => {
  return apiClient.put(`/users/users/${userId}`, userData, {
    headers: {
      Authorization: `Bearer ${token}`,
    },
  });
};

export const deleteUser = (userId, token) => {
  return apiClient.delete(`/users/users/${userId}`, {
    headers: {
      Authorization: `Bearer ${token}`,
    },
  });
};

export const updateDevice = (deviceId, deviceData, token) => {
  return apiClient.put(`/devices/devices/${deviceId}`, deviceData, {
    headers: {
      Authorization: `Bearer ${token}`,
    },
  });
};

export const deleteDevice = (deviceId, token) => {
  return apiClient.delete(`/devices/devices/${deviceId}`, {
    headers: {
      Authorization: `Bearer ${token}`,
    },
  });
};

export const deleteAuthUser = (username, token) => {
  return apiClient.delete(`auth/auth/${username}`, {
    headers: {
      Authorization: `Bearer ${token}`,
    },
  });
};

export const deleteDevicesByOwner = (ownerId, token) => {
  return apiClient.delete(`/devices/devices/by-owner/${ownerId}`, {
    headers: {
      Authorization: `Bearer ${token}`,
    },
  });
};

export const getDevicesByOwner = (ownerId, token) => {
  return apiClient.get(`/devices/devices/owner/${ownerId}`, {
    headers: {
      Authorization: `Bearer ${token}`,
    },
  });
};

export const getConsumptionData = (deviceId, date, token) => {
  return apiClient.get(`/monitoring/monitoring/consumption/${deviceId}?date=${date}`, {
    headers: {
      Authorization: `Bearer ${token}`,
    },
  });
};

// Chat API functions
export const getChatMessages = (userId, token) => {
  return apiClient.get(`/chat/chat/messages/${userId}`, {
    headers: {
      Authorization: `Bearer ${token}`,
    },
  });
};

export const getChatSessions = (token) => {
  return apiClient.get('/chat/chat/sessions', {
    headers: {
      Authorization: `Bearer ${token}`,
    },
  });
};

export const getChatWebSocketUrl = (userId, token, role = 'user') => {
  const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
  return `${protocol}//${window.location.host}/chat/chat/ws/${userId}?token=${token}&role=${role}`;
};

export const getUnreadCount = (userId, role, token) => {
  return apiClient.get(`/chat/chat/unread-count/${userId}?role=${role}`, {
    headers: {
      Authorization: `Bearer ${token}`,
    },
  });
};

export const markMessagesRead = (userId, role, token) => {
  return apiClient.post(`/chat/chat/mark-read/${userId}?role=${role}`, {}, {
    headers: {
      Authorization: `Bearer ${token}`,
    },
  });
};


export default apiClient;