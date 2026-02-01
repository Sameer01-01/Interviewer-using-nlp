# AI Interviewer - Git Setup Guide

## The Issue

You were seeing 10,000+ changes because Git was trying to track the `venv/` (virtual environment) folder, which contains thousands of Python library files that should never be committed to version control.

## What I Fixed

1. **Created `.gitignore`** - This file tells Git which files/folders to ignore
2. **Excluded the following:**
   - `venv/` - Virtual environment (users should create their own)
   - `__pycache__/` - Python cache files
   - `.env` - Environment variables (contains API keys)
   - IDE files (.vscode, .idea)
   - OS files (.DS_Store, Thumbs.db)
   - Log files and temporary files

## How to Commit Your Code

Now you can commit only the necessary files:

```bash
# 1. Check what will be committed (should be much smaller now)
git status

# 2. Add only the project files (not venv)
git add .

# 3. Create a commit
git commit -m "Add AI Interviewer application with frontend"

# 4. Push to GitHub
git push origin main
```

## Files That WILL Be Committed

- `*.py` - All Python source files
- `frontend/` - Frontend HTML, CSS, and JavaScript
- `requirements.txt` - Python dependencies list
- `README.md` - Documentation
- `.env.example` - Example environment file (without secrets)
- `.gitignore` - Git ignore rules

## Files That WON'T Be Committed

- `venv/` - Virtual environment (~10,000 files) ❌
- `.env` - Your API keys ❌
- `__pycache__/` - Python cache ❌
- Model cache files ❌

## Setting Up on Another Machine

When someone clones your repo, they'll need to:

```bash
# 1. Clone the repo
git clone <your-repo-url>
cd ai-interviewer

# 2. Create virtual environment
python -m venv venv
.\venv\Scripts\activate  # Windows
# or: source venv/bin/activate  # Mac/Linux

# 3. Install dependencies
pip install -r requirements.txt

# 4. Download spaCy model
python -m spacy download en_core_web_sm

# 5. Install FFmpeg (Windows)
winget install --id Gyan.FFmpeg -e

# 6. Create .env file with their own API key
cp .env.example .env
# Edit .env and add GEMINI_API_KEY

# 7. Run the application
python main.py
```

## Verify Before Pushing

Run this to see what will be committed:

```bash
git status
```

You should see around 20-30 files, NOT 10,000!
