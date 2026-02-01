# Installing FFmpeg for AI Interviewer

## Problem

The error you're seeing occurs because **Whisper requires FFmpeg** to process audio files. FFmpeg is not included with Python and must be installed separately on Windows.

## Solution: Install FFmpeg on Windows

### Option 1: Using Chocolatey (Recommended - Easiest)

If you have Chocolatey package manager installed:

1. Open PowerShell as Administrator
2. Run:
   ```powershell
   choco install ffmpeg
   ```
3. Restart your terminal
4. Verify installation: `ffmpeg -version`

### Option 2: Manual Installation

1. **Download FFmpeg:**
   - Go to: https://www.gyan.dev/ffmpeg/builds/
   - Download: `ffmpeg-release-essentials.zip` (the latest version)

2. **Extract the files:**
   - Extract the ZIP file to a location like: `C:\ffmpeg`
   - You should have a folder structure like: `C:\ffmpeg\bin\ffmpeg.exe`

3. **Add FFmpeg to PATH:**
   - Press `Win + X` and select "System"
   - Click "Advanced system settings"
   - Click "Environment Variables"
   - Under "System variables", find and select "Path"
   - Click "Edit"
   - Click "New"
   - Add: `C:\ffmpeg\bin` (or wherever you extracted it)
   - Click "OK" on all windows

4. **Verify installation:**
   - Open a **new** Command Prompt or PowerShell window
   - Run: `ffmpeg -version`
   - You should see FFmpeg version information

### Option 3: Using Winget (Windows 11/10)

If you have Windows Package Manager:

```powershell
winget install ffmpeg
```

## After Installing FFmpeg

1. **Close your current terminal** where the backend server is running (Ctrl+C)
2. **Open a new terminal** (this is important - the new terminal will have the updated PATH)
3. Navigate to the project directory:
   ```powershell
   cd "d:\05 projects\nlp test\ai-interviewer"
   ```
4. Activate the virtual environment:
   ```powershell
   .\venv\Scripts\activate
   ```
5. Start the server:
   ```powershell
   python main.py
   ```
6. Refresh your browser and try the interview again!

## Verification

To verify FFmpeg is working, open a new terminal and run:

```powershell
ffmpeg -version
```

You should see output showing the FFmpeg version and configuration.

## Still Having Issues?

If you still get errors after installing FFmpeg:

1. Make sure you opened a **new** terminal window after installation
2. Verify FFmpeg is in your PATH: `where ffmpeg` (should show the path to ffmpeg.exe)
3. Try restarting your computer to ensure PATH changes take effect

## Why is FFmpeg Needed?

Whisper (the speech-to-text library) uses FFmpeg to:

- Convert audio formats (WebM from browser → format Whisper can process)
- Resample audio to the correct sample rate
- Extract audio data for transcription

Without FFmpeg, Whisper cannot process the audio files from your browser.
