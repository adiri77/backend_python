const express = require('express');
const app = express();
const PORT = 5000;

app.use(express.json());

// Test endpoint
app.get('/api/test', (req, res) => {
  res.json({ 
    message: 'Express backend is working!',
    timestamp: new Date().toISOString(),
    status: 'success'
  });
});

// Health check
app.get('/api/health', (req, res) => {
  res.json({ 
    status: 'ok',
    service: 'ModuMentor Express Backend',
    timestamp: new Date().toISOString()
  });
});

app.listen(PORT, () => {
  console.log(`🚀 Test server running on http://localhost:${PORT}`);
  console.log(`🔧 Test API available at http://localhost:${PORT}/api/test`);
  console.log(`❤️ Health check at http://localhost:${PORT}/api/health`);
}); 