# 🚨 SETUP REQUIRED: Python Installation

## Your Current Status

**Issue Detected**: Python is not properly installed on your system.

The `python` command points to a Windows Store redirect, not an actual Python installation.

## Solution: Install Python Properly

### Step 1: Download Python

1. Visit: **https://www.python.org/downloads/**
2. Click **"Download Python 3.12"** (or latest version)
3. **IMPORTANT**: During installation:
   - ✅ Check "Add Python to PATH"
   - ✅ Check "Install for all users" (optional)
   - Click "Install Now"

### Step 2: Verify Installation

After installation, open a **NEW** PowerShell window and run:

```powershell
python --version
# Should show: Python 3.12.x
```

### Step 3: Run the Toll System

Once Python is installed, navigate back to this directory and run:

```powershell
cd "A:\D drive\python\vn-extract"
.\start-local.ps1
```

---

## Alternative: Use Pre-installed Python (If Available)

If you have Python installed elsewhere, you can find it:

```powershell
# Search for Python installations
Get-ChildItem -Path "C:\Program Files" -Filter python.exe -Recurse -ErrorAction SilentlyContinue
Get-ChildItem -Path "C:\Program Files (x86)" -Filter python.exe -Recurse -ErrorAction SilentlyContinue
Get-ChildItem -Path "$env:LOCALAPPDATA\Programs" -Filter python.exe -Recurse -ErrorAction SilentlyContinue
```

If found, you can use it directly:
```powershell
# Example if Python is at C:\Python312\python.exe
C:\Python312\python.exe -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r backend\requirements.txt
# ... continue with setup
```

---

## Quick Alternative: Run with Docker (Recommended)

If you prefer not to install Python, you can use **Docker** instead, which bundles everything:

1. **Install Docker Desktop**: https://www.docker.com/products/docker-desktop/
2. **Start Docker Desktop**
3. **Run the system**:
   ```powershell
   cd "A:\D drive\python\vn-extract"
   
   # Copy environment file
   Copy-Item .env.example .env
   
   # Start all services
   docker-compose up --build
   ```

4. **Access**: http://localhost:8000

---

## Manual Setup (Advanced)

If you can't install Python or Docker, here are the key requirements:

**What the system needs:**
- Python 3.11 or 3.12
- pip (Python package manager)
- Virtual environment support

**Core dependencies:**
- FastAPI (web framework)
- SQLAlchemy (database)
- YOLOv8 (object detection)
- EasyOCR (text recognition)
- OpenCV (image processing)

---

## Need Help?

1. Check if Python is in your PATH:
   ```powershell
   $env:PATH -split ';' | Select-String python
   ```

2. Disable Windows Store Python redirect:
   ```powershell
   # Open Windows Settings
   # Apps > Apps & Features > App Execution Aliases
   # Turn OFF "App Installer" python.exe entries
   ```

3. See detailed setup instructions in: **LOCAL_SETUP.md**

---

## Summary

✅ **Recommended Path**: Install Docker (easiest, most reliable)
✅ **Alternative Path**: Install Python 3.12 from python.org
❌ **Won't Work**: Windows Store Python alias (current situation)

After installing either Docker or Python, return here and run the appropriate start script!
