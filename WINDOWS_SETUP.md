# WINDOWS_SETUP.md

# Quick Start Guide for Windows

## Step-by-Step Setup

### 1. Ensure Docker Desktop is Running
- Open Docker Desktop
- Wait for it to fully start (whale icon in system tray)

### 2. Open PowerShell or Command Prompt
- Press `Win + R`
- Type `powershell` or `cmd`
- Press Enter

### 3. Navigate to Project Directory
```powershell
cd path\to\embeddings-app
```

### 4. Build and Start Services
```powershell
docker-compose up --build
```

**What happens:**
- Downloads PostgreSQL image (~200MB)
- Downloads Python base image (~400MB)
- Installs Python packages (including ML model, ~1GB first time)
- Starts database and web app

**First run takes 5-10 minutes** due to downloads.

### 5. Wait for Startup
Look for these messages:
```
db_1   | database system is ready to accept connections
app_1  | Uvicorn running on http://0.0.0.0:8000
```

### 6. Open Your Browser
Navigate to: **http://localhost:8000**

## Common Windows Issues

### Port 5432 Already in Use
If you have PostgreSQL installed locally:
```powershell
# Stop local PostgreSQL service
net stop postgresql-x64-14
```

Or change the port in `docker-compose.yml`:
```yaml
ports:
  - "5433:5432"  # Use 5433 instead
```

### Docker Not Found
- Install Docker Desktop from: https://www.docker.com/products/docker-desktop/
- Restart your computer after installation

### WSL 2 Required
- Docker Desktop may prompt to install WSL 2
- Follow the prompts or visit: https://aka.ms/wsl2

### Slow Performance
- Increase Docker resources:
  - Open Docker Desktop
  - Settings → Resources
  - Increase CPU and Memory
  - Recommended: 2 CPUs, 4GB RAM

## Testing the App

### Test 1: Add Some Text
1. Click "Add Text" tab
2. Enter: "Python is a programming language"
3. Click "Add Embedding"
4. Add more examples:
   - "JavaScript is used for web development"
   - "Machine learning uses neural networks"
   - "Docker containers help with deployment"

### Test 2: Search
1. Click "Search" tab
2. Search for: "coding languages"
3. See similar texts ranked by similarity

### Test 3: Visualize
1. Click "3D Visualization" tab
2. Click "Load Visualization"
3. Rotate the 3D plot to explore embedding space

## Stopping the Application

### Graceful Stop (keeps data)
Press `Ctrl + C` in the terminal, then:
```powershell
docker-compose down
```

### Complete Cleanup (removes all data)
```powershell
docker-compose down -v
```

## Restarting Later

Just run:
```powershell
docker-compose up
```

No `--build` needed unless you change code.

## Viewing Logs

```powershell
# All logs
docker-compose logs

# Just app logs
docker-compose logs app

# Just database logs
docker-compose logs db

# Follow logs in real-time
docker-compose logs -f
```

## Accessing Database Directly

```powershell
docker-compose exec db psql -U postgres -d embeddings_db
```

Then run SQL:
```sql
-- View all embeddings
SELECT id, text FROM embeddings;

-- Check vector extension
SELECT * FROM pg_extension WHERE extname = 'vector';

-- Exit
\q
```

## File Locations

- **Source code**: `app/` folder
- **Database data**: Docker volume (managed by Docker)
- **Logs**: Use `docker-compose logs`

## Next Steps

- Modify `app/main.py` to add features
- Changes auto-reload (no restart needed)
- Customize UI in the HTML template
- Try different embedding models in `embeddings_service.py`

## Getting Help

Check if containers are running:
```powershell
docker-compose ps
```

Restart specific service:
```powershell
docker-compose restart app
```

Rebuild after code changes:
```powershell
docker-compose up --build app
```
