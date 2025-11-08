# Quick Setup Guide

## Prerequisites

Make sure you have Node.js and npm installed:
- Node.js v16 or higher
- npm (comes with Node.js)

## Installation Steps

1. **Navigate to frontend directory:**
```bash
cd frontend
```

2. **Install dependencies:**
```bash
npm install
```

3. **Start the development server:**
```bash
npm run dev
```

4. **Open your browser:**
Navigate to `http://localhost:3000`

## Important Notes

- Make sure the FastAPI backend is running on `http://localhost:8000` before using the frontend
- The frontend will automatically connect to the backend API
- If you see CORS errors, check that the backend is running and CORS is enabled

## Troubleshooting

### npm command not found
Install Node.js from: https://nodejs.org/

### Port 3000 already in use
The dev server will automatically try the next available port, or you can change it in `vite.config.js`

### Cannot connect to backend
1. Verify backend is running: `curl http://localhost:8000/health`
2. Check the API URL in `src/services/api.js`
3. Check browser console for detailed errors

