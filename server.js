const http = require('http');
const fs = require('fs');
const path = require('path');
const { spawn } = require('child_process');

const PORT = 5000;

const MIME_TYPES = {
    '.html': 'text/html',
    '.js': 'text/javascript',
    '.css': 'text/css',
    '.json': 'application/json',
    '.png': 'image/png',
    '.jpg': 'image/jpg',
    '.gif': 'image/gif',
    '.svg': 'image/svg+xml',
    '.ico': 'image/x-icon'
};

const ALLOWED_FLAGS = [
    '-sn', '-PR', '-R', '-sS', '-sT', '-sU', '-p-', '-sV', '-O', '-A', 
    '-f', '-D', 'RND:10', '--script', 'vuln', '-sA'
];

const server = http.createServer((req, res) => {
    // CORS headers
    res.setHeader('Access-Control-Allow-Origin', '*');
    res.setHeader('Access-Control-Allow-Methods', 'GET, POST, OPTIONS');
    res.setHeader('Access-Control-Allow-Headers', 'Content-Type');

    if (req.method === 'OPTIONS') {
        res.writeHead(200);
        res.end();
        return;
    }

    if (req.method === 'POST' && req.url === '/scan') {
        let body = '';
        req.on('data', chunk => {
            body += chunk.toString();
        });

        req.on('end', () => {
            try {
                const data = JSON.parse(body);
                const target = data.target || '';
                const args = data.args || [];

                let safeArgs = [];
                for (const arg of args) {
                    const parts = arg.split(' ');
                    for (const part of parts) {
                        if (ALLOWED_FLAGS.includes(part)) {
                            safeArgs.push(part);
                        }
                    }
                }

                // Security check to prevent evasion or shell injection
                if (!target || target.includes(';') || target.includes('|') || target.includes('&')) {
                    res.writeHead(400, { 'Content-Type': 'application/json' });
                    res.end(JSON.stringify({ error: 'Invalid target specified' }));
                    return;
                }

                const nmapArgs = [...safeArgs, target];
                
                // Run the nmap command with a 60 second timeout
                const nmapProcess = spawn('nmap', nmapArgs, { timeout: 60000 });
                
                let output = '';
                let errorOutput = '';

                nmapProcess.stdout.on('data', (data) => {
                    output += data.toString();
                });

                nmapProcess.stderr.on('data', (data) => {
                    errorOutput += data.toString();
                });

                nmapProcess.on('error', (err) => {
                    if (err.code === 'ENOENT') {
                        res.writeHead(200, { 'Content-Type': 'application/json' });
                        res.end(JSON.stringify({ output: "Error: Nmap is not installed or not found in system PATH. Please install Nmap from https://nmap.org/download.html" }));
                    } else {
                        res.writeHead(500, { 'Content-Type': 'application/json' });
                        res.end(JSON.stringify({ error: err.message }));
                    }
                });

                nmapProcess.on('close', (code) => {
                    if (code !== 0 && !output) {
                        output = `Command failed with exit code ${code}. Is Nmap installed?\n${errorOutput}`;
                    } else if (!output && errorOutput) {
                        output = errorOutput;
                    }
                    
                    res.writeHead(200, { 'Content-Type': 'application/json' });
                    res.end(JSON.stringify({ output: output }));
                });

            } catch (e) {
                res.writeHead(500, { 'Content-Type': 'application/json' });
                res.end(JSON.stringify({ error: e.message }));
            }
        });
        return;
    }

    // Serve static files (like Python's SimpleHTTPRequestHandler)
    if (req.method === 'GET') {
        let filePath = '.' + req.url;
        if (filePath === './') {
            filePath = './index.html';
        }

        const extname = String(path.extname(filePath)).toLowerCase();
        const contentType = MIME_TYPES[extname] || 'application/octet-stream';

        fs.readFile(filePath, (err, content) => {
            if (err) {
                if (err.code === 'ENOENT') {
                    res.writeHead(404);
                    res.end('File not found');
                } else {
                    res.writeHead(500);
                    res.end('Internal Server Error: ' + err.code);
                }
            } else {
                res.writeHead(200, { 'Content-Type': contentType });
                res.end(content, 'utf-8');
            }
        });
    }
});

server.listen(PORT, '127.0.0.1', () => {
    console.log(`Node.js Backend Server running at http://127.0.0.1:${PORT}`);
});
