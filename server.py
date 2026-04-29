import http.server
import socketserver
import json
import subprocess
import os

PORT = 5000

class ScanHandler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(200)
        self.end_headers()

    def do_POST(self):
        if self.path == '/scan':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            
            try:
                data = json.loads(post_data.decode('utf-8'))
                target = data.get('target', '')
                args = data.get('args', [])

                # Security check to prevent evasion or shell injection
                safe_args = []
                allowed_flags = ['-sn', '-PR', '-R', '-sS', '-sT', '-sU', '-p-', '-sV', '-O', '-A', '-f', '-D', 'RND:10', '--script', 'vuln', '-sA']
                for arg in args:
                    for part in arg.split():
                        if part in allowed_flags:
                            safe_args.append(part)
                
                # Check target (basic sanity check)
                if not target or ';' in target or '|' in target or '&' in target:
                    self.send_response(400)
                    self.end_headers()
                    self.wfile.write(json.dumps({'error': 'Invalid target specified'}).encode())
                    return

                # Construct Nmap command
                cmd = ['nmap'] + safe_args + [target]
                
                # Run the command
                try:
                    result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
                    output = result.stdout if result.returncode == 0 else result.stderr
                    if not output and result.returncode != 0:
                        output = f"Command failed with exit code {result.returncode}. Is Nmap installed?"
                except FileNotFoundError:
                    output = "Error: Nmap is not installed or not found in system PATH. Please install Nmap from https://nmap.org/download.html"
                except subprocess.TimeoutExpired:
                    output = "Error: Scan timed out after 60 seconds."

                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({'output': output}).encode())

            except Exception as e:
                self.send_response(500)
                self.end_headers()
                self.wfile.write(json.dumps({'error': str(e)}).encode())
        else:
            self.send_response(404)
            self.end_headers()

with socketserver.TCPServer(("", PORT), ScanHandler) as httpd:
    print(f"Backend Server running at http://127.0.0.1:{PORT}")
    httpd.serve_forever()
