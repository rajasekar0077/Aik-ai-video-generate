#!/usr/bin/env python3
import os
import json
from http.server import HTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlparse, parse_qs
from dotenv import load_dotenv
import requests
import subprocess
from datetime import datetime

# Load env
load_dotenv()

# Ensure videos dir
Path('../videos').mkdir(exist_ok=True)

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/':
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            
            html = open('../templates/index.html').read().replace(
                'href="{{ url_for(', "'{{ url_for("
            ).replace('src="{{ url_for(', "'{{ url_for(")
            
            self.wfile.write(html.encode())
        
        elif self.path.startswith('/videos'):
            videos_dir = Path('../videos')
            videos = [v.name for v in videos_dir.glob('*.mp4')]
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({'videos': [{'name': v} for v in videos]}).encode())
        
        else:
            self.send_response(404)
            self.end_headers()

if __name__ == '__main__':
    print("🎬 Text-to-Video Server running on http://localhost:5000")
    server = HTTPServer(('0.0.0.0', 5000), Handler)
    server.serve_forever()
