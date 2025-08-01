from fastapi import FastAPI, Request, HTTPException, Depends, status, Response
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import httpx
import os
from typing import Optional
import secrets
from urllib.parse import urlencode
from dotenv import load_dotenv
import time
import json
import subprocess

# Load environment variables from .env file
load_dotenv()

app = FastAPI(title="GitHub OAuth Login", version="1.0.0")

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Templates
templates = Jinja2Templates(directory="templates")

# GitHub OAuth Configuration
GITHUB_CLIENT_ID = os.getenv("GITHUB_CLIENT_ID", "your_github_client_id")
GITHUB_CLIENT_SECRET = os.getenv("GITHUB_CLIENT_SECRET", "your_github_client_secret")
GITHUB_REDIRECT_URI = "http://localhost:8000/auth/github/callback"
GITHUB_AUTH_URL = "https://github.com/login/oauth/authorize"
GITHUB_TOKEN_URL = "https://github.com/login/oauth/access_token"
GITHUB_USER_URL = "https://api.github.com/user"
GITHUB_REPOS_URL = "https://api.github.com/user/repos"

# In-memory session storage (use Redis in production)
sessions = {}

def is_authenticated(request: Request) -> bool:
    """Check if user is authenticated"""
    session_id = request.cookies.get("session_id")
    return session_id is not None and session_id in sessions

@app.get("/", response_class=HTMLResponse)
async def login_page(request: Request):
    """Render the login page"""
    return templates.TemplateResponse("login.html", {"request": request})

@app.get("/auth/github")
async def github_login():
    """Redirect to GitHub OAuth"""
    # Generate state parameter for security
    state = secrets.token_urlsafe(32)
    
    # Store state in session (in production, use proper session management)
    sessions[state] = {"state": state}
    
    # Build GitHub OAuth URL
    params = {
        "client_id": GITHUB_CLIENT_ID,
        "redirect_uri": GITHUB_REDIRECT_URI,
        "scope": "read:user user:email",
        "state": state
    }
    
    auth_url = f"{GITHUB_AUTH_URL}?{urlencode(params)}"
    return RedirectResponse(url=auth_url)

@app.get("/auth/github/callback")
async def github_callback(code: str, state: str):
    """Handle GitHub OAuth callback"""
    # Verify state parameter
    if state not in sessions:
        raise HTTPException(status_code=400, detail="Invalid state parameter")
    
    # Exchange code for access token
    async with httpx.AsyncClient() as client:
        token_response = await client.post(
            GITHUB_TOKEN_URL,
            data={
                "client_id": GITHUB_CLIENT_ID,
                "client_secret": GITHUB_CLIENT_SECRET,
                "code": code,
                "redirect_uri": GITHUB_REDIRECT_URI
            },
            headers={"Accept": "application/json"}
        )
        
        if token_response.status_code != 200:
            raise HTTPException(status_code=400, detail="Failed to get access token")
        
        token_data = token_response.json()
        access_token = token_data.get("access_token")
        
        if not access_token:
            raise HTTPException(status_code=400, detail="No access token received")
        
        # Get user information
        user_response = await client.get(
            GITHUB_USER_URL,
            headers={
                "Authorization": f"token {access_token}",
                "Accept": "application/vnd.github.v3+json"
            }
        )
        
        if user_response.status_code != 200:
            raise HTTPException(status_code=400, detail="Failed to get user information")
        
        user_data = user_response.json()
        
        # Store user data and access token in session
        session_id = secrets.token_urlsafe(32)
        sessions[session_id] = {
            "user_id": user_data["id"],
            "username": user_data["login"],
            "name": user_data.get("name", user_data["login"]),
            "avatar_url": user_data.get("avatar_url"),
            "email": user_data.get("email"),
            "access_token": access_token  # Store token for API calls
        }
        
        # Clean up old state
        if state in sessions:
            del sessions[state]
        
        # Redirect to dashboard with session
        response = RedirectResponse(url="/dashboard")
        response.set_cookie(key="session_id", value=session_id, httponly=True, max_age=3600)
        return response

@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request):
    """User dashboard after successful login"""
    session_id = request.cookies.get("session_id")
    
    if not session_id or session_id not in sessions:
        return RedirectResponse(url="/")
    
    user_data = sessions[session_id]
    return templates.TemplateResponse("dashboard.html", {
        "request": request,
        "user": user_data
    })

@app.get("/repositories", response_class=HTMLResponse)
async def repositories(request: Request):
    """Display user's GitHub repositories"""
    session_id = request.cookies.get("session_id")
    
    if not session_id or session_id not in sessions:
        return RedirectResponse(url="/")
    
    user_data = sessions[session_id]
    access_token = user_data.get("access_token")
    
    if not access_token:
        return RedirectResponse(url="/")
    
    # Fetch user repositories
    async with httpx.AsyncClient() as client:
        repos_response = await client.get(
            GITHUB_REPOS_URL,
            headers={
                "Authorization": f"token {access_token}",
                "Accept": "application/vnd.github.v3+json"
            },
            params={"sort": "updated", "per_page": 50}
        )
        
        if repos_response.status_code != 200:
            return templates.TemplateResponse("error.html", {
                "request": request,
                "error": "Failed to fetch repositories"
            })
        
        repositories = repos_response.json()
    
    return templates.TemplateResponse("repositories.html", {
        "request": request,
        "user": user_data,
        "repositories": repositories
    })

@app.get("/import/{owner}/{repo}")
async def import_repository(request: Request, owner: str, repo: str):
    """Import a GitHub repository"""
    session_id = request.cookies.get("session_id")
    
    if not session_id or session_id not in sessions:
        return RedirectResponse(url="/")
    
    user_data = sessions[session_id]
    access_token = user_data.get("access_token")
    
    if not access_token:
        return RedirectResponse(url="/")
    
    # Create project directory
    project_id = f"{owner}_{repo}_{int(time.time())}"
    project_dir = f"projects/{project_id}"
    os.makedirs(project_dir, exist_ok=True)
    
    # Clone repository
    import subprocess
    try:
        clone_url = f"https://github.com/{owner}/{repo}.git"
        subprocess.run(["git", "clone", clone_url, project_dir], check=True)
        
        # Create Docker configuration
        create_docker_config(project_dir)
        
        return RedirectResponse(url=f"/project/{project_id}")
    except subprocess.CalledProcessError:
        return templates.TemplateResponse("error.html", {
            "request": request,
            "error": f"Failed to import repository {owner}/{repo}"
        })

@app.get("/project/{project_id}", response_class=HTMLResponse)
async def project_view(request: Request, project_id: str):
    """View project details and Docker sandbox"""
    session_id = request.cookies.get("session_id")
    
    if not session_id or session_id not in sessions:
        return RedirectResponse(url="/")
    
    user_data = sessions[session_id]
    project_dir = f"projects/{project_id}"
    
    if not os.path.exists(project_dir):
        return templates.TemplateResponse("error.html", {
            "request": request,
            "error": "Project not found"
        })
    
    # Get project files
    project_files = get_project_files(project_dir)
    
    return templates.TemplateResponse("project.html", {
        "request": request,
        "user": user_data,
        "project_id": project_id,
        "project_files": project_files
    })

@app.post("/run/{project_id}")
async def run_project(request: Request, project_id: str):
    """Run project in Docker sandbox"""
    session_id = request.cookies.get("session_id")
    
    if not session_id or session_id not in sessions:
        return RedirectResponse(url="/")
    
    project_dir = f"projects/{project_id}"
    
    if not os.path.exists(project_dir):
        return {"success": False, "error": "Project not found"}
    
    start_time = time.time()
    
    # Run Docker container
    try:
        result = run_docker_container(project_dir, project_id)
        execution_time = round(time.time() - start_time, 2)
        
        return {
            "success": True, 
            "output": result,
            "execution_time": execution_time
        }
    except Exception as e:
        execution_time = round(time.time() - start_time, 2)
        return {
            "success": False, 
            "error": str(e),
            "execution_time": execution_time
        }

@app.get("/logout")
async def logout():
    """Logout user"""
    response = RedirectResponse(url="/")
    response.delete_cookie("session_id")
    return response

@app.get("/demo")
async def create_demo_project(request: Request):
    """Create a demo project for testing the Replit environment"""
    session_id = request.cookies.get("session_id")
    
    if not session_id or session_id not in sessions:
        return RedirectResponse(url="/")
    
    # Create demo project
    project_id = "demo"
    project_dir = f"projects/{project_id}"
    os.makedirs(project_dir, exist_ok=True)
    
    # Create demo Python file if it doesn't exist
    demo_file = os.path.join(project_dir, "main.py")
    if not os.path.exists(demo_file):
        demo_content = '''#!/usr/bin/env python3
"""
Welcome to the Replit Environment Demo!

This is a sample Python project that demonstrates various features
of the Replit-like environment including:
- Code editing with Monaco Editor
- Real-time execution
- Docker sandbox
- File management
"""

import time
import random
import math

def fibonacci(n):
    """Calculate the nth Fibonacci number"""
    if n <= 1:
        return n
    return fibonacci(n-1) + fibonacci(n-2)

def bubble_sort(arr):
    """Sort an array using bubble sort algorithm"""
    n = len(arr)
    for i in range(n):
        for j in range(0, n-i-1):
            if arr[j] > arr[j+1]:
                arr[j], arr[j+1] = arr[j+1], arr[j]
    return arr

def main():
    print("🚀 Welcome to Replit Environment!")
    print("=" * 40)
    
    # Demonstrate basic operations
    print("1. Basic Operations:")
    numbers = [random.randint(1, 100) for _ in range(10)]
    print(f"   Random numbers: {numbers}")
    
    # Demonstrate sorting
    print("\\n2. Sorting Demo:")
    sorted_numbers = bubble_sort(numbers.copy())
    print(f"   Sorted: {sorted_numbers}")
    
    # Demonstrate Fibonacci
    print("\\n3. Fibonacci Sequence:")
    for i in range(10):
        fib = fibonacci(i)
        print(f"   F({i}) = {fib}")
    
    # Demonstrate mathematical operations
    print("\\n4. Mathematical Operations:")
    pi = math.pi
    e = math.e
    print(f"   π ≈ {pi:.6f}")
    print(f"   e ≈ {e:.6f}")
    print(f"   π × e ≈ {pi * e:.6f}")
    
    # Demonstrate timing
    print("\\n5. Performance Test:")
    start_time = time.time()
    fibonacci(20)
    end_time = time.time()
    print(f"   Fibonacci(20) took {end_time - start_time:.4f} seconds")
    
    print("\\n✅ Demo completed successfully!")
    print("You can now edit this code and run it again!")

if __name__ == "__main__":
    main()
'''
        with open(demo_file, 'w', encoding='utf-8') as f:
            f.write(demo_content)
    
    return RedirectResponse(url=f"/project/{project_id}")

@app.get("/file/{project_id}/{filename}")
async def get_file(project_id: str, filename: str, request: Request):
    """Get file content for the Replit editor"""
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    project_dir = f"projects/{project_id}"
    file_path = os.path.join(project_dir, filename)
    
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File not found")
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        return Response(content=content, media_type="text/plain")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error reading file: {str(e)}")

@app.post("/save/{project_id}/{filename}")
async def save_file(project_id: str, filename: str, request: Request):
    """Save file content from the Replit editor"""
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    try:
        body = await request.json()
        content = body.get("content", "")
    except:
        raise HTTPException(status_code=400, detail="Invalid JSON body")
    
    project_dir = f"projects/{project_id}"
    file_path = os.path.join(project_dir, filename)
    
    # Ensure project directory exists
    os.makedirs(project_dir, exist_ok=True)
    
    try:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        return {"success": True, "message": "File saved successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error saving file: {str(e)}")

@app.get("/files/{project_id}")
async def list_files(project_id: str, request: Request):
    """List all files in a project for the file explorer"""
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    project_dir = f"projects/{project_id}"
    
    if not os.path.exists(project_dir):
        return []
    
    files = []
    try:
        for filename in os.listdir(project_dir):
            file_path = os.path.join(project_dir, filename)
            if os.path.isfile(file_path):
                stat = os.stat(file_path)
                files.append({
                    "name": filename,
                    "size": stat.st_size,
                    "modified": stat.st_mtime
                })
        return files
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error listing files: {str(e)}")

# Helper functions
def create_docker_config(project_dir):
    """Create Docker configuration for the project"""
    dockerfile_content = """# Multi-stage build for better security
FROM python:3.11-slim as base

# Install system dependencies
RUN apt-get update && apt-get install -y \\
    git \\
    && rm -rf /var/lib/apt/lists/*

# Create non-root user
RUN useradd -m -u 1000 appuser

# Set working directory
WORKDIR /app

# Copy project files
COPY . /app/

# Install Python dependencies if requirements.txt exists
RUN if [ -f requirements.txt ]; then pip install -r requirements.txt; fi

# Change ownership to non-root user
RUN chown -R appuser:appuser /app

# Switch to non-root user
USER appuser

# Expose port (if needed)
EXPOSE 8000

# Default command
CMD ["python", "main.py"]
"""
    
    docker_compose_content = f"""version: '3.8'
services:
  app:
    build: .
    container_name: {os.path.basename(project_dir)}
    ports:
      - "8000:8000"
    volumes:
      - .:/app
    environment:
      - PYTHONUNBUFFERED=1
    restart: unless-stopped
    security_opt:
      - no-new-privileges:true
    read_only: true
    tmpfs:
      - /tmp
      - /var/tmp
"""
    
    # Write Dockerfile
    with open(f"{project_dir}/Dockerfile", "w") as f:
        f.write(dockerfile_content)
    
    # Write docker-compose.yml
    with open(f"{project_dir}/docker-compose.yml", "w") as f:
        f.write(docker_compose_content)

def get_project_files(project_dir):
    """Get list of project files"""
    files = []
    for root, dirs, filenames in os.walk(project_dir):
        for filename in filenames:
            if filename.startswith('.') or filename in ['__pycache__', '.git']:
                continue
            filepath = os.path.join(root, filename)
            rel_path = os.path.relpath(filepath, project_dir)
            files.append({
                'name': filename,
                'path': rel_path,
                'size': os.path.getsize(filepath)
            })
    return sorted(files, key=lambda x: x['path'])

def run_docker_container(project_dir, project_id):
    """Run project in Docker container"""
    try:
        # Build Docker image
        subprocess.run([
            "docker", "build", "-t", f"project-{project_id}", project_dir
        ], check=True, capture_output=True)
        
        # Run container
        result = subprocess.run([
            "docker", "run", "--rm", 
            "--name", f"container-{project_id}",
            "--memory", "512m",
            "--cpus", "1",
            "--network", "none",
            f"project-{project_id}"
        ], capture_output=True, text=True, timeout=30)
        
        return {
            'stdout': result.stdout,
            'stderr': result.stderr,
            'return_code': result.returncode
        }
    except subprocess.TimeoutExpired:
        # Kill container if it times out
        subprocess.run(["docker", "kill", f"container-{project_id}"], 
                      capture_output=True)
        return {
            'stdout': '',
            'stderr': 'Execution timed out after 30 seconds',
            'return_code': -1
        }
    except Exception as e:
        return {
            'stdout': '',
            'stderr': str(e),
            'return_code': -1
        }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000) 