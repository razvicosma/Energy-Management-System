import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { Container, CssBaseline, ThemeProvider, createTheme } from '@mui/material';
import Welcome from './components/Home';
import Login from './components/Login';
import AdminDashboard from './components/AdminDashboard';
import UserDevices from './components/UserDevices';
import ConsumptionChart from './components/ConsumptionChart';
import ProtectedRoute from './components/ProtectedRoute';
import Header from './components/Header';
import UserChatButton from './components/UserChatButton';
import './App.css';

const theme = createTheme({
  palette: {
    mode: 'light',
  },
});

function App() {
  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <Router>
        <Header />
        <Container component="main" sx={{ mt: 4, mb: 4 }}>
          <Routes>
            <Route path="/" element={<Welcome />} />
            <Route path="/login" element={<Login />} />


            <Route
              path="/admin"
              element={
                <ProtectedRoute allowedRoles={['ADMIN']}>
                  <AdminDashboard />
                </ProtectedRoute>
              }
            />
            <Route
              path="/home"
              element={
                <ProtectedRoute allowedRoles={['CLIENT', 'ADMIN']}>
                  <UserDevices />
                </ProtectedRoute>
              }
            />
            {/* New Route for Consumption Chart */}
            <Route
              path="/consumption/:device_id"
              element={
                <ProtectedRoute allowedRoles={['CLIENT', 'ADMIN']}>
                  <ConsumptionChart />
                </ProtectedRoute>
              }
            />
          </Routes>
        </Container>
      </Router>
    </ThemeProvider>
  );
}

export default App;

