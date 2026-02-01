# AI Interviewer Frontend

A simple, user-friendly web interface for the AI Interviewer application.

## Features

- **Easy Setup**: Enter job role, experience level, and number of questions
- **Voice Recording**: Record your answers using your microphone
- **Real-time Evaluation**: See your scores and feedback immediately
- **Final Report**: View comprehensive performance analysis

## How to Use

### 1. Start the Backend Server

First, make sure the backend server is running:

```bash
cd ..
python main.py
```

The backend should be running on `http://localhost:8000`

### 2. Open the Frontend

Simply open `index.html` in your web browser:

- **Windows**: Double-click `index.html` or right-click → Open with → Your browser
- **Mac/Linux**: Open with your preferred browser

### 3. Complete the Interview

1. **Setup**: Fill in the form with your job role, experience level, and number of questions
2. **Answer Questions**: For each question:
   - Click "Start Recording" to begin recording your answer
   - Speak your answer clearly
   - Click "Stop Recording" when finished
   - Click "Submit Answer" to evaluate
3. **View Results**: See your transcript, scores, and feedback for each answer
4. **Final Report**: After all questions, view your overall performance report

## Requirements

- Modern web browser (Chrome, Firefox, Safari, Edge)
- Microphone access (you'll be prompted to allow this)
- Backend server running on `http://localhost:8000`

## Troubleshooting

### Microphone Not Working

- Make sure you've granted microphone permissions to your browser
- Check that your microphone is properly connected
- Try refreshing the page and allowing permissions again

### Cannot Connect to Backend

- Verify the backend server is running: `python main.py`
- Check that it's running on port 8000
- Look for any error messages in the browser console (F12)

### CORS Errors

- Make sure you've updated the backend `main.py` with CORS middleware
- Restart the backend server after making changes

## Technical Details

- **Framework**: Vanilla JavaScript (no dependencies)
- **Styling**: Tailwind CSS (via CDN)
- **Audio Recording**: MediaRecorder API
- **API Communication**: Fetch API

## File Structure

```
frontend/
├── index.html    # Main HTML interface
├── app.js        # Application logic
└── README.md     # This file
```
