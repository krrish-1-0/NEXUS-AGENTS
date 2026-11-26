#!/usr/bin/env python3
"""
NEXUS-AGENTS // INTERACTIVE MULTI-AGENT STUDIO SERVER
Location: C:\\Users\\kapta\\GitHub\\NEXUS-AGENTS\\server.py
"""

import os
import sys
import json
import asyncio
import http.server
import socketserver
import urllib.parse
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
from nexus_swarm import NexusOrchestrator, TRENDING_INTERNET_PROJECTS

PORT = 8085

class NexusHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/api/projects":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            self.wfile.write(json.dumps(TRENDING_INTERNET_PROJECTS).encode("utf-8"))
            return
        elif parsed.path.startswith("/api/run"):
            query = urllib.parse.parse_qs(parsed.query)
            proj_id = query.get("id", ["BROWSER_AGENT"])[0]

            orchestrator = NexusOrchestrator()
            res = asyncio.run(orchestrator.execute_parallel_workflow(proj_id))

            all_logs = []
            all_logs.extend(orchestrator.atlas.log_history)
            all_logs.extend(orchestrator.vulcan.log_history)
            all_logs.extend(orchestrator.nova.log_history)
            all_logs.extend(orchestrator.aegis.log_history)

            payload = {
                "result": res,
                "logs": all_logs
            }

            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            self.wfile.write(json.dumps(payload).encode("utf-8"))
            return
        else:
            super().do_GET()

def run_server():
    os.chdir(BASE_DIR)
    with socketserver.TCPServer(("", PORT), NexusHandler) as httpd:
        print(f"[+] NEXUS MULTI-AGENT STUDIO RUNNING AT: http://localhost:{PORT}")
        print("[+] Serving web interface and parallel agent orchestration pipeline.")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n[*] Studio server terminated.")

if __name__ == "__main__":
    run_server()
