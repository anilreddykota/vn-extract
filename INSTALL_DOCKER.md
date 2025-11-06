# Installing Docker on Windows

## Quick Install Steps

1. **Download Docker Desktop for Windows**
   - Visit: https://www.docker.com/products/docker-desktop/
   - Click "Download for Windows"
   - Run the installer

2. **System Requirements**
   - Windows 10 64-bit: Pro, Enterprise, or Education (Build 19041 or higher)
   - OR Windows 11 64-bit
   - WSL 2 feature enabled
   - Virtualization enabled in BIOS

3. **Installation Steps**
   ```powershell
   # After downloading DockerDesktop.exe
   # Run the installer and follow the wizard
   # Restart your computer when prompted
   ```

4. **Verify Installation**
   ```powershell
   docker --version
   docker-compose --version
   ```

5. **Start Docker Desktop**
   - Open Docker Desktop from Start Menu
   - Wait for it to start (icon will turn green)
   - You should see "Docker Desktop is running"

## After Docker is Installed

Return to the project directory and run:
```powershell
cd "A:\D drive\python\vn-extract"
.\setup.ps1
```

## Alternative: Manual Docker Commands

```powershell
# Copy environment file
Copy-Item .env.example .env

# Build and start services
docker-compose up --build -d

# View logs
docker-compose logs -f app

# Access application
# Browser: http://localhost:8000
```
