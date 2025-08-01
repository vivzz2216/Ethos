# GitHub OAuth Login Application with Replit-like Environment

A beautiful, modern application with GitHub OAuth authentication, repository management, and a **full Replit-like IDE environment** built with FastAPI.

## ✨ Features

- 🔐 **GitHub OAuth Authentication** - Secure login using GitHub's OAuth 2.0
- 📚 **Repository Browser** - View and manage your GitHub repositories
- 🎯 **Replit-like IDE** - Full-featured code editor with Monaco Editor
- 🐳 **Docker Sandbox** - Run imported repositories in isolated containers
- 🎨 **Modern UI/UX** - Beautiful, responsive design with VS Code-like interface
- 📱 **Mobile Responsive** - Works perfectly on all devices
- 🔒 **Secure Sessions** - HTTP-only cookies with proper session management
- ⚡ **Fast Performance** - Built with FastAPI for high performance
- 🛡️ **Container Security** - Isolated execution with resource limits

## 🚀 New: Replit-like Environment

### Code Editor Features
- **Monaco Editor** - The same editor used by VS Code and Replit
- **Syntax Highlighting** - Support for Python, JavaScript, HTML, CSS, JSON, Markdown
- **Multiple Tabs** - Edit multiple files simultaneously
- **File Explorer** - Browse and manage project files
- **Auto-save** - Automatic file saving with notifications
- **Real-time Editing** - Instant code changes and updates

### Execution Environment
- **One-Click Run** - Execute code with a single button click
- **Real-time Output** - Live console output and error display
- **Docker Sandbox** - Secure, isolated execution environment
- **Performance Metrics** - Execution time and resource usage
- **Multiple Panels** - Console, Problems, and Docker information

### File Management
- **File Tree Navigation** - Visual file browser with file sizes
- **Tab Management** - Open, close, and switch between files
- **File Operations** - Create, edit, save, and manage files
- **Refresh Support** - Update file list dynamically

## Screenshots

### Login Page
- Clean, modern design with GitHub branding
- Animated background elements
- Responsive layout for all screen sizes

### Dashboard
- User profile display with GitHub avatar
- Account information and statistics
- Feature cards highlighting security benefits
- Quick access to repositories

### Repository Browser
- Browse all your GitHub repositories
- View repository details (language, stars, forks)
- Import repositories for Docker execution

### Replit-like IDE
- **VS Code-style interface** with dark theme
- **Monaco Editor** with syntax highlighting
- **File explorer sidebar** with project files
- **Multiple tabs** for editing different files
- **Output panels** for console, problems, and Docker info
- **Real-time execution** with live output

## Setup Instructions

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. GitHub OAuth App Configuration

You need to create a GitHub OAuth App to get your Client ID and Client Secret:

1. **Go to GitHub Settings:**
   - Visit [GitHub Developer Settings](https://github.com/settings/developers)
   - Click "New OAuth App"

2. **Fill in the OAuth App details:**
   - **Application name:** Your app name (e.g., "My Replit Environment")
   - **Homepage URL:** `http://localhost:8000`
   - **Authorization callback URL:** `http://localhost:8000/auth/github/callback`
   - **Description:** Optional description

3. **Get your credentials:**
   - After creating the app, you'll get a **Client ID** and **Client Secret**
   - Keep these secure and never commit them to version control

### 3. Docker Installation (Optional - for sandbox features)

For the Docker sandbox functionality, you'll need Docker installed:

#### Windows:
1. Download [Docker Desktop for Windows](https://www.docker.com/products/docker-desktop)
2. Install and start Docker Desktop
3. Ensure Docker is running (check system tray icon)

#### macOS:
1. Download [Docker Desktop for Mac](https://www.docker.com/products/docker-desktop)
2. Install and start Docker Desktop

#### Linux:
```bash
# Ubuntu/Debian
sudo apt-get update
sudo apt-get install docker.io docker-compose
sudo systemctl start docker
sudo systemctl enable docker

# Add user to docker group (optional)
sudo usermod -aG docker $USER
```

#### Verify Docker Installation:
```bash
python test_docker.py
```

### 4. Environment Variables

Create a `.env` file in the project root:

```env
GITHUB_CLIENT_ID=your_github_client_id_here
GITHUB_CLIENT_SECRET=your_github_client_secret_here
```

**⚠️ Important:** Replace the placeholder values with your actual GitHub OAuth credentials.

### 5. Run the Application

#### Option 1: Local Development (Recommended)
```bash
# Install dependencies
pip install -r requirements.txt

# Run with uvicorn
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Or run with Python
python main.py
```

#### Option 2: Docker Deployment
```bash
# Build and run with Docker Compose
docker-compose up --build

# Or run individual containers
docker build -t github-oauth-app .
docker run -p 8000:8000 --env-file .env github-oauth-app
```

**Note:** Docker is only required for the sandbox execution features. The basic authentication, repository browsing, and code editing will work without Docker.

### 6. Access the Application

Open your browser and navigate to:
- **Login Page:** http://localhost:8000
- **API Documentation:** http://localhost:8000/docs

## Project Structure

```
Ethos_major/
├── main.py                 # FastAPI application
├── requirements.txt        # Python dependencies
├── README.md              # This file
├── .env                   # Environment variables (create this)
├── Dockerfile             # Docker configuration
├── docker-compose.yml     # Docker Compose setup
├── templates/
│   ├── login.html         # Login page template
│   ├── dashboard.html     # Dashboard template
│   ├── repositories.html  # Repository browser
│   ├── project.html       # Replit-like IDE environment
│   └── error.html         # Error page
├── static/
│   ├── styles.css         # CSS styles (includes Replit theme)
│   └── script.js          # JavaScript functionality
├── projects/              # Imported repositories
│   └── demo/              # Demo project with sample code
│       ├── main.py        # Demo Python code
│       └── README.md      # Demo documentation
└── sessions/              # Session storage (created automatically)
```

## How It Works

### Authentication Flow
1. **User visits login page** → Beautiful UI with GitHub login button
2. **Clicks "Continue with GitHub"** → Redirected to GitHub OAuth
3. **GitHub authorization** → User authorizes the application
4. **Callback handling** → FastAPI processes the OAuth callback
5. **Session creation** → User session is created and stored
6. **Dashboard access** → User is redirected to personalized dashboard

### Repository Management
1. **Browse repositories** → View all GitHub repositories with details
2. **Import repository** → Clone repository to local projects directory
3. **Docker setup** → Automatic Docker configuration generation
4. **IDE access** → Open in Replit-like environment

### Replit-like IDE Experience
1. **File Explorer** → Browse project files in sidebar
2. **Code Editor** → Edit files with Monaco Editor (VS Code-like)
3. **Multiple Tabs** → Work on multiple files simultaneously
4. **Real-time Execution** → Run code with live output
5. **Output Panels** → Console, problems, and Docker information

### Docker Sandbox Execution
1. **Container build** → Build Docker image from project files
2. **Secure execution** → Run in isolated container with resource limits
3. **Output capture** → Real-time stdout/stderr capture
4. **Cleanup** → Automatic container cleanup after execution

## Security Features

- ✅ **OAuth 2.0 Protocol** - Industry standard authentication
- ✅ **State Parameter** - Prevents CSRF attacks
- ✅ **HTTP-Only Cookies** - Secure session storage
- ✅ **HTTPS Ready** - Configured for production deployment
- ✅ **Session Management** - Proper session handling
- ✅ **Container Isolation** - Docker containers with resource limits
- ✅ **Non-root Execution** - Containers run as non-root user
- ✅ **Network Isolation** - Containers run without network access
- ✅ **Timeout Protection** - Automatic container termination
- ✅ **Memory Limits** - 512MB memory limit per container

## Production Deployment

For production deployment, consider:

1. **Use HTTPS** - Configure SSL certificates
2. **Environment Variables** - Use proper secret management
3. **Database Sessions** - Replace in-memory sessions with Redis/PostgreSQL
4. **Load Balancer** - For high availability
5. **Monitoring** - Add logging and monitoring

## Customization

### Styling
- Modify `static/styles.css` to change the appearance
- Update colors, fonts, and animations as needed
- Customize the Replit-like theme

### Functionality
- Edit `main.py` to add additional routes and features
- Modify templates in the `templates/` directory
- Extend the Monaco Editor configuration

### GitHub Scopes
- Update the `scope` parameter in `main.py` to request additional permissions
- Common scopes: `read:user`, `user:email`, `repo`, `gist`

## Troubleshooting

### Common Issues

1. **"Invalid state parameter"**
   - Clear browser cookies and try again
   - Check if the session storage is working

2. **"Failed to get access token"**
   - Verify your GitHub OAuth credentials
   - Check that the callback URL matches exactly

3. **"No access token received"**
   - Ensure your GitHub OAuth app is properly configured
   - Check the GitHub Developer Settings

4. **Monaco Editor not loading**
   - Check internet connection (CDN required)
   - Verify browser console for errors

5. **Docker execution fails**
   - Ensure Docker is installed and running
   - Check Docker permissions and group membership

### Debug Mode

Run with debug logging:
```bash
uvicorn main:app --reload --log-level debug
```

## Contributing

Feel free to submit issues and enhancement requests!

## License

This project is open source and available under the [MIT License](LICENSE).

---

**Happy coding in your Replit-like environment! 🚀** 