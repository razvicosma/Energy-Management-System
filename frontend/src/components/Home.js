import React, { useEffect } from 'react';
import { useNavigate } from 'react-router-dom';

function Home() {
  const navigate = useNavigate();
  const token = localStorage.getItem('token');

  useEffect(() => {
    if (token) {
      navigate('/home');
    }
  }, [token, navigate]);
  
  return (
    <div>
      <h1>Welcome</h1>
      <p>Please log in to continue.</p>
    </div>
  );
}

export default Home;
