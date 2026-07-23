import socket
import http.server
import socketserver
import os
import sys

def get_local_ips():
    ips = []
    try:
        # Resolve hostname
        hostname = socket.gethostname()
        for ip in socket.gethostbyname_ex(hostname)[2]:
            if not ip.startswith("127.") and not ip.startswith("169.254."):
                ips.append(ip)
    except Exception:
        pass
    
    # Fallback to connection routing
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        if ip not in ips and not ip.startswith("127."):
            ips.append(ip)
        s.close()
    except Exception:
        pass
        
    if not ips:
        ips = ["127.0.0.1"]
    return ips

def find_free_port(start_port=8000):
    port = start_port
    while port < start_port + 100:
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.bind(("", port))
                return port
        except OSError:
            port += 1
    return start_port

def generate_download_page(ips, port):
    base_dir = os.path.dirname(os.path.abspath(__file__))
    target_path = os.path.join(base_dir, "download_apk.html")
    
    primary_ip = ips[0]
    download_url = f"http://{primary_ip}:{port}/FocusEye-debug.apk"
    
    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>FocusEye - Mobile Installation</title>
    <!-- Outfit Font -->
    <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;700&display=swap" rel="stylesheet">
    <!-- QRCode.js Library -->
    <script src="https://cdnjs.cloudflare.com/ajax/libs/qrcodejs/1.0.0/qrcode.min.js"></script>
    <style>
        :root {{
            --bg-color: #0b0f19;
            --card-bg: rgba(17, 24, 39, 0.7);
            --accent-color: #00ffcc;
            --accent-gradient: linear-gradient(135deg, #00ffcc, #00b7ff);
            --text-main: #f3f4f6;
            --text-muted: #9ca3af;
            --border-color: rgba(0, 255, 204, 0.25);
        }}

        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}

        body {{
            font-family: 'Outfit', sans-serif;
            background-color: var(--bg-color);
            background-image: 
                radial-gradient(at 0% 0%, rgba(0, 255, 204, 0.05) 0px, transparent 50%),
                radial-gradient(at 100% 100%, rgba(0, 183, 255, 0.05) 0px, transparent 50%);
            color: var(--text-main);
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 2rem;
        }}

        .container {{
            background: var(--card-bg);
            backdrop-filter: blur(16px);
            -webkit-backdrop-filter: blur(16px);
            border: 1px solid var(--border-color);
            border-radius: 24px;
            padding: 3rem;
            max-width: 650px;
            width: 100%;
            box-shadow: 0 20px 40px rgba(0, 0, 0, 0.5), inset 0 1px 0 rgba(255, 255, 255, 0.05);
            text-align: center;
        }}

        .logo {{
            font-size: 2rem;
            font-weight: 700;
            margin-bottom: 0.5rem;
            background: var(--accent-gradient);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            display: inline-block;
            letter-spacing: -0.5px;
        }}

        .subtitle {{
            color: var(--text-muted);
            margin-bottom: 2.5rem;
            font-size: 1.1rem;
        }}

        .qr-section {{
            background: rgba(255, 255, 255, 0.03);
            border: 1px solid rgba(255, 255, 255, 0.05);
            border-radius: 20px;
            padding: 2rem;
            display: inline-block;
            margin-bottom: 2.5rem;
        }}

        #qrcode {{
            background: white;
            padding: 1rem;
            border-radius: 12px;
            display: inline-block;
        }}

        #qrcode img {{
            display: block;
        }}

        .url-box {{
            margin-top: 1.5rem;
            font-family: monospace;
            background: rgba(0, 0, 0, 0.3);
            padding: 0.8rem 1.2rem;
            border-radius: 8px;
            font-size: 0.95rem;
            color: var(--accent-color);
            border: 1px solid rgba(0, 255, 204, 0.1);
            word-break: break-all;
        }}

        .btn-download {{
            display: inline-block;
            text-decoration: none;
            color: #0b0f19;
            background: var(--accent-gradient);
            font-weight: 600;
            padding: 1rem 2rem;
            border-radius: 12px;
            font-size: 1.1rem;
            transition: all 0.3s ease;
            box-shadow: 0 4px 15px rgba(0, 255, 204, 0.3);
            margin-bottom: 2.5rem;
            cursor: pointer;
        }}

        .btn-download:hover {{
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(0, 255, 204, 0.5);
        }}

        .instructions {{
            text-align: left;
            background: rgba(255, 255, 255, 0.02);
            border-radius: 16px;
            padding: 1.8rem;
            border: 1px solid rgba(255, 255, 255, 0.05);
        }}

        .instructions h3 {{
            font-size: 1.2rem;
            margin-bottom: 1rem;
            color: var(--text-main);
            font-weight: 600;
        }}

        .instructions ol {{
            padding-left: 1.2rem;
            color: var(--text-muted);
            line-height: 1.6;
        }}

        .instructions li {{
            margin-bottom: 0.8rem;
        }}

        .instructions strong {{
            color: var(--text-main);
        }}
        
        .ip-list {{
            margin-top: 1.5rem;
            font-size: 0.85rem;
            color: var(--text-muted);
            line-height: 1.4;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="logo">FocusEye App Center</div>
        <p class="subtitle">Download & install the Android application on your phone</p>
        
        <div class="qr-section">
            <div id="qrcode"></div>
            <div class="url-box" id="urlBox">{download_url}</div>
        </div>

        <div>
            <a class="btn-download" href="/FocusEye-debug.apk" download>Download APK Directly</a>
        </div>

        <div class="instructions">
            <h3>Installation Steps:</h3>
            <ol>
                <li>Ensure your mobile and this computer are connected to the <strong>same Wi-Fi / Local Network</strong>.</li>
                <li>Scan the QR code above or type the URL address in your phone's browser.</li>
                <li>Download the <strong>FocusEye-debug.apk</strong> file to your device.</li>
                <li>Tap the downloaded file. When prompted, allow installation from <strong>"Unknown Sources"</strong> (your browser or file manager).</li>
                <li>Open FocusEye on your mobile and approve <strong>Camera Permission</strong>.</li>
            </ol>
        </div>
        
        <div class="ip-list">
            Alternative server URLs: <br>
            {"<br>".join([f"http://{ip}:{port}/download_apk.html" for ip in ips])}
        </div>
    </div>

    <script>
        // Generate QR code dynamically using the URL of this page's host, but targeting the APK download
        var downloadUrl = window.location.origin + "/FocusEye-debug.apk";
        document.getElementById("urlBox").innerText = downloadUrl;
        
        var qrcode = new QRCode(document.getElementById("qrcode"), {{
            text: downloadUrl,
            width: 200,
            height: 200,
            colorDark : "#0b0f19",
            colorLight : "#ffffff",
            correctLevel : QRCode.CorrectLevel.H
        }});
    </script>
</body>
</html>
"""
    with open(target_path, "w", encoding="utf-8") as f:
        f.write(html_content)
    print(f"Generated mobile installation page at: {target_path}")

def start_server(ips, port):
    base_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(base_dir)
    
    Handler = http.server.SimpleHTTPRequestHandler
    
    class CustomHTTPRequestHandler(Handler):
        def end_headers(self):
            self.send_header('Access-Control-Allow-Origin', '*')
            super().end_headers()
            
        def translate_path(self, path):
            import posixpath
            import urllib.parse
            
            # Parse the path
            parsed = urllib.parse.urlparse(path)
            path_str = posixpath.normpath(urllib.parse.unquote(parsed.path))
            
            # Redirect root/index requests to the frontend directory
            if path_str in ('/', '/index.html', '\\', '\\index.html'):
                return os.path.join(base_dir, 'frontend', 'index.html')
            
            # Redirect css/js requests to the frontend directory
            if path_str.startswith('/css/') or path_str.startswith('/js/') or path_str.startswith('\\css\\') or path_str.startswith('\\js\\'):
                relative = path_str.lstrip('/\\')
                return os.path.join(base_dir, 'frontend', relative)
                
            # Fall back to root directory for other files (APK, download page)
            return super().translate_path(path)
            
    print("\n" + "="*60)
    print(" FOCUSEYE LOCAL NETWORK APK DISTRIBUTION SERVER ")
    print("="*60)
    print(f"Server is running on port {port}.")
    print("\nScan the QR code on the page or visit one of the URLs below on your phone:")
    for ip in ips:
        print(f" -> http://{ip}:{port}/download_apk.html")
    print("="*60 + "\n")
    
    try:
        with socketserver.ThreadingTCPServer(("", port), CustomHTTPRequestHandler) as httpd:
            httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down the server...")
        sys.exit(0)

if __name__ == "__main__":
    ips = get_local_ips()
    port = find_free_port(8000)
    generate_download_page(ips, port)
    start_server(ips, port)
