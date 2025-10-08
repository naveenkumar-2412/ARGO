#!/usr/bin/env python3
"""
Argo Data Explorer Launcher

This script provides easy commands to launch different components of the Argo Data Explorer:
- MCP Server
- Streamlit UI
- Both together
"""

import sys
import subprocess
import os
import signal
import time
from pathlib import Path
import argparse
import threading

class ArgoLauncher:
    def __init__(self):
        self.project_root = Path(__file__).parent
        self.venv_python = self.project_root / ".venv" / "Scripts" / "python.exe"
        self.mcp_server_path = self.project_root / "mcp_server.py"
        self.streamlit_app_path = self.project_root / "streamlit_app.py"
        
        # Process tracking
        self.processes = []
        
    def check_environment(self):
        """Check if virtual environment and files exist."""
        if not self.venv_python.exists():
            print("❌ Virtual environment not found. Please run:")
            print("   python3 -m venv .venv")
            print("   source .venv/bin/activate")
            print("   pip install -r requirements.txt")
            return False
            
        if not self.mcp_server_path.exists():
            print(f"❌ MCP server not found at {self.mcp_server_path}")
            return False
            
        if not self.streamlit_app_path.exists():
            print(f"❌ Streamlit app not found at {self.streamlit_app_path}")
            return False
            
        return True
    
    def start_mcp_server(self):
        """Start the MCP server."""
        print("🚀 Starting MCP Server...")
        try:
            process = subprocess.Popen(
                [str(self.venv_python), str(self.mcp_server_path)],
                cwd=str(self.project_root)
            )
            self.processes.append(("MCP Server", process))
            print(f"✅ MCP Server started (PID: {process.pid})")
            return process
        except Exception as e:
            print(f"❌ Failed to start MCP server: {e}")
            return None
    
    def start_streamlit(self):
        """Start the Streamlit UI."""
        print("🌐 Starting Streamlit UI...")
        try:
            process = subprocess.Popen(
                [str(self.venv_python), "-m", "streamlit", "run", str(self.streamlit_app_path), 
                 "--server.port=8501", "--server.address=localhost"],
                cwd=str(self.project_root)
            )
            self.processes.append(("Streamlit UI", process))
            print("✅ Streamlit UI started")
            print("🌐 Access the UI at: http://localhost:8501")
            return process
        except Exception as e:
            print(f"❌ Failed to start Streamlit: {e}")
            return None
    
    def start_both(self):
        """Start both MCP server and Streamlit UI."""
        print("🚀 Starting Argo Data Explorer (Full System)...")
        print("=" * 50)
        
        # Start MCP server in background
        mcp_process = self.start_mcp_server()
        if not mcp_process:
            return
        
        # Wait a moment for MCP server to initialize
        time.sleep(2)
        
        # Start Streamlit UI
        streamlit_process = self.start_streamlit()
        if not streamlit_process:
            self.cleanup()
            return
        
        print("=" * 50)
        print("🎉 Argo Data Explorer is now running!")
        print("📊 Dashboard: http://localhost:8501")
        print("🔧 MCP Server: Running in background")
        print("💡 Press Ctrl+C to stop all services")
        print("=" * 50)
        
        # Wait for processes
        try:
            while True:
                # Check if processes are still running
                for name, process in self.processes:
                    if process.poll() is not None:
                        print(f"⚠️  {name} stopped unexpectedly")
                        self.cleanup()
                        return
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n🛑 Shutting down...")
            self.cleanup()
    
    def cleanup(self):
        """Clean up all running processes."""
        for name, process in self.processes:
            if process.poll() is None:  # Still running
                print(f"🛑 Stopping {name}...")
                process.terminate()
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    print(f"⚡ Force killing {name}...")
                    process.kill()
        
        self.processes = []
        print("✅ All services stopped")
    
    def test_connections(self):
        """Test database and API connections."""
        print("🧪 Testing connections...")
        
        try:
            # Test imports
            sys.path.append(str(self.project_root))
            from config.settings import DB_USER, DB_PASS, DB_HOST, DB_PORT, DB_NAME, GOOGLE_API_KEY
            
            # Test database connection
            try:
                from sqlalchemy import create_engine
                db_url = f"postgresql+psycopg2://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
                engine = create_engine(db_url)
                with engine.connect():
                    pass
                print("✅ Database connection: OK")
            except Exception as e:
                print(f"❌ Database connection: FAILED ({e})")
            
            # Test API key
            if "YOUR_GOOGLE_API_KEY" in GOOGLE_API_KEY:
                print("❌ Google API key: NOT CONFIGURED")
            else:
                print("✅ Google API key: CONFIGURED")
            
            # Test data files
            data_dir = self.project_root / "data" / "netcdf_files"
            if data_dir.exists():
                nc_files = list(data_dir.glob("*.nc"))
                print(f"✅ NetCDF files: {len(nc_files)} found")
            else:
                print("❌ NetCDF files: Directory not found")
            
            # Test vector database
            vector_db_dir = self.project_root / "vector_db"
            if vector_db_dir.exists():
                print("✅ Vector database: Directory exists")
            else:
                print("❌ Vector database: Directory not found")
                
        except Exception as e:
            print(f"❌ Test failed: {e}")
    
    def show_status(self):
        """Show current system status."""
        print("📊 Argo Data Explorer Status")
        print("=" * 40)
        
        # Check running processes
        try:
            # Check if Streamlit is running
            result = subprocess.run(
                ["lsof", "-i", ":8501"], 
                capture_output=True, 
                text=True
            )
            if result.returncode == 0:
                print("✅ Streamlit UI: Running on port 8501")
            else:
                print("❌ Streamlit UI: Not running")
        except:
            print("❓ Streamlit UI: Status unknown")
        
        # System checks
        self.test_connections()

def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Argo Data Explorer Launcher",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python launch.py ui          # Start Streamlit UI only
  python launch.py mcp         # Start MCP server only  
  python launch.py start       # Start both services
  python launch.py test        # Test connections
  python launch.py status      # Show system status
        """
    )
    
    parser.add_argument(
        'command', 
        choices=['ui', 'mcp', 'start', 'test', 'status'],
        help='Command to execute'
    )
    
    if len(sys.argv) == 1:
        # No arguments provided, show help
        parser.print_help()
        sys.exit(1)
    
    args = parser.parse_args()
    launcher = ArgoLauncher()
    
    # Check environment first
    if args.command in ['ui', 'mcp', 'start'] and not launcher.check_environment():
        sys.exit(1)
    
    # Execute command
    try:
        if args.command == 'ui':
            launcher.start_streamlit()
            # Keep process running
            while True:
                time.sleep(1)
                
        elif args.command == 'mcp':
            launcher.start_mcp_server()
            # Keep process running
            while True:
                time.sleep(1)
                
        elif args.command == 'start':
            launcher.start_both()
            
        elif args.command == 'test':
            launcher.test_connections()
            
        elif args.command == 'status':
            launcher.show_status()
            
    except KeyboardInterrupt:
        print("\n🛑 Interrupted by user")
        launcher.cleanup()
    except Exception as e:
        print(f"❌ Error: {e}")
        launcher.cleanup()
        sys.exit(1)

if __name__ == "__main__":
    main()