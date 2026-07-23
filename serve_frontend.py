import http.server
import socketserver
import os
import sys

PORT = 8000
DIRECTORY = "frontend"

class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DIRECTORY, **kwargs)

def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    frontend_path = os.path.join(base_dir, DIRECTORY)
    
    if not os.path.exists(frontend_path):
        print(f"Error: Directory '{DIRECTORY}' not found at {frontend_path}", file=sys.stderr)
        sys.exit(1)
        
    os.chdir(base_dir)
    
    print(f"=== Starting FocusEye Web Application ===")
    
    # Enable address reuse to avoid 'Address already in use' errors
    socketserver.TCPServer.allow_reuse_address = True
    
    # Try finding an available port starting from 8000
    port = PORT
    httpd = None
    while port < PORT + 20:
        try:
            httpd = socketserver.TCPServer(("127.0.0.1", port), Handler)
            break
        except OSError as e:
            print(f"Port {port} is occupied or reserved by OS ({e}). Trying next port...")
            port += 1
            
    if not httpd:
        print("Error: Could not find any free port between 8000 and 8020.", file=sys.stderr)
        sys.exit(1)

    print(f"Local URL:  http://localhost:{port}")
    print(f"Serving from directory: {frontend_path}")
    print("Press Ctrl+C or stop debugging in VS Code to terminate.")
    
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
    except Exception as e:
        import traceback
        print("\n--- SERVER ERROR DIAGNOSTIC ---", file=sys.stderr)
        traceback.print_exc(file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
