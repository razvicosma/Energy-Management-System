import React, { useState, useEffect } from 'react';
import { useParams } from 'react-router-dom';
import { Container, Typography, Box, TextField, Button, CircularProgress, Alert } from '@mui/material';
import { DatePicker } from '@mui/x-date-pickers/DatePicker';
import { AdapterDayjs } from '@mui/x-date-pickers/AdapterDayjs';
import { LocalizationProvider } from '@mui/x-date-pickers/LocalizationProvider';
import dayjs from 'dayjs';
import { getConsumptionData } from '../services/api';
import { Line } from 'react-chartjs-2';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
} from 'chart.js';

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend
);

function ConsumptionChart() {
  const { device_id } = useParams();
  const [selectedDate, setSelectedDate] = useState(dayjs());
  const [consumptionData, setConsumptionData] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const fetchConsumption = async (date) => {
    setLoading(true);
    setError(null);
    try {
      const formattedDate = date.format('YYYY-MM-DD');
      const response = await getConsumptionData(device_id, formattedDate);
      setConsumptionData(response.data);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to fetch consumption data.');
      setConsumptionData([]);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchConsumption(selectedDate);
  }, [device_id, selectedDate]);

  const chartData = {
    labels: consumptionData.map(item => dayjs(item.timestamp).format('HH:00')),
    datasets: [
      {
        label: 'Hourly Consumption (kWh)',
        data: consumptionData.map(item => item.hourly_value),
        fill: false,
        backgroundColor: 'rgb(75, 192, 192)',
        borderColor: 'rgba(75, 192, 192, 0.2)',
      },
    ],
  };

  const options = {
    responsive: true,
    plugins: {
      legend: {
        position: 'top',
      },
      title: {
        display: true,
        text: `Energy Consumption for ${selectedDate.format('MMMM D, YYYY')}`,
      },
    },
    scales: {
      y: {
        beginAtZero: true,
        title: {
            display: true,
            text: 'Consumption (kWh)'
        }
      },
      x: {
        title: {
            display: true,
            text: 'Hour of the day'
        }
      }
    }
  };

  return (
    <Container maxWidth="lg">
      <Typography variant="h4" component="h2" gutterBottom>
        Hourly Consumption for Device: {device_id}
      </Typography>

      <Box sx={{ my: 3, display: 'flex', alignItems: 'center', gap: 2 }}>
        <LocalizationProvider dateAdapter={AdapterDayjs}>
          <DatePicker
            label="Select Date"
            value={selectedDate}
            onChange={(newValue) => setSelectedDate(newValue)}
            renderInput={(params) => <TextField {...params} />}
          />
        </LocalizationProvider>
        <Button variant="contained" onClick={() => fetchConsumption(selectedDate)} disabled={loading}>
          Load Data
        </Button>
      </Box>

      {loading && <CircularProgress />}
      {error && <Alert severity="error">{error}</Alert>}

      {!loading && !error && consumptionData.length === 0 && (
        <Typography variant="body1">No consumption data available for the selected date.</Typography>
      )}

      {!loading && !error && consumptionData.length > 0 && (
        <Box sx={{ mt: 3 }}>
          <Line data={chartData} options={options} />
        </Box>
      )}
    </Container>
  );
}

export default ConsumptionChart;