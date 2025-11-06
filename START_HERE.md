# ⚠️ ACTION REQUIRED - Read This First!

## Current Situation

You're trying to run the **Expressway Toll System**, but your system needs either:
- ✅ **Python 3.11+** (currently not properly installed)
- ✅ **Docker** (not installed)

## Choose Your Path

### 🐳 Option 1: Docker (Easiest - Recommended)

**Pros**: Everything bundled, no dependency issues, production-ready
**Time**: 10 minutes

1. Download Docker Desktop: https://www.docker.com/products/docker-desktop/
2. Install and start Docker Desktop
3. Open PowerShell and run:
   ```powershell
   cd "A:\D drive\python\vn-extract"
   Copy-Item .env.example .env
   docker-compose up --build
   ```
4. Open browser: http://localhost:8000

**See**: `INSTALL_DOCKER.md` for detailed steps

---

### 🐍 Option 2: Python (More Control)

**Pros**: Direct control, easier debugging, lighter weight
**Time**: 15 minutes

1. Download Python 3.12: https://www.python.org/downloads/
   - ⚠️ **IMPORTANT**: Check "Add Python to PATH" during installation!
2. Open a **NEW** PowerShell window
3. Verify: `python --version` (should show Python 3.12.x)
4. Run:
   ```powershell
   cd "A:\D drive\python\vn-extract"
   .\start-local.ps1
   ```
5. Open browser: http://localhost:8000

**See**: `LOCAL_SETUP.md` for detailed steps

---

## Your Current Issue

```
python --version
>>> ERROR: The file cannot be accessed by the system
```

This means Python is not properly installed. The `python` command is pointing to a Windows Store redirect, not a real installation.

---

## Quick Fix for Windows Store Python Issue

1. Open Windows Settings
2. Go to: **Apps > Apps & Features > App Execution Aliases**
3. **Turn OFF** both "App Installer" python.exe entries
4. Install real Python from python.org (see Option 2 above)

---

## What This Project Does

This is a complete **ANPR (Automatic Number Plate Recognition) Toll System** with:
- 🎥 Live camera feed capture
- 🤖 AI-powered license plate detection (YOLOv8)
- 📝 Text recognition (EasyOCR)
- 💰 Automatic toll calculation
- 📊 Real-time monitoring dashboard
- 🐳 Docker containerization
- 🧪 Full test suite

---

## Project Files Reference

- `README.md` - Complete documentation (read after setup)
- `SETUP_HELP.md` - Python installation help
- `INSTALL_DOCKER.md` - Docker installation guide  
- `LOCAL_SETUP.md` - Python local setup guide
- `QUICKSTART.md` - Command reference
- `start-local.ps1` - Automatic Python setup script
- `setup.ps1` - Docker setup script

---

## Get Help

**Files to read based on your choice:**

| If you choose... | Read this file... |
|------------------|-------------------|
| Docker path | `INSTALL_DOCKER.md` |
| Python path | `LOCAL_SETUP.md` → `SETUP_HELP.md` |
| After setup | `README.md` → `QUICKSTART.md` |

---

## Next Steps

1. **Choose**: Docker or Python
2. **Install**: Follow the guide for your choice
3. **Run**: Use the appropriate start script
4. **Enjoy**: Access http://localhost:8000 🎉

**Questions?** Check the documentation files listed above!
