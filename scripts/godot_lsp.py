#!/usr/bin/env python3
"""
Godot LSP Client - Connect to Godot's Language Server Protocol

Usage:
    python godot_lsp.py --project-path ~/Projects/metalball definition Ball
    python godot_lsp.py --project-path ~/Projects/metalball hover scripts/ball.gd:15:10
    python godot_lsp.py --project-path ~/Projects/metalball completion scripts/ball.gd:20:15
    python godot_lsp.py --project-path ~/Projects/metalball symbols Ball
    python godot_lsp.py --project-path ~/Projects/metalball diagnostics
"""

import argparse
import json
import socket
import sys
import os
from pathlib import Path


class GodotLSPClient:
    """Simple LSP client for Godot's Language Server"""
    
    def __init__(self, host="127.0.0.1", port=6005):
        self.host = host
        self.port = port
        self.sock = None
        self.msg_id = 0
        
    def connect(self):
        """Connect to Godot LSP server"""
        try:
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock.connect((self.host, self.port))
            self.sock.settimeout(5.0)
            return True
        except ConnectionRefusedError:
            print(f"Error: Could not connect to Godot LSP server at {self.host}:{self.port}", file=sys.stderr)
            print("Make sure Godot is running with: godot --path <project> --lsp-port 6005 --headless", file=sys.stderr)
            return False
        except Exception as e:
            print(f"Error connecting: {e}", file=sys.stderr)
            return False
    
    def send_message(self, method, params=None):
        """Send LSP JSON-RPC message"""
        self.msg_id += 1
        message = {
            "jsonrpc": "2.0",
            "id": self.msg_id,
            "method": method,
            "params": params or {}
        }
        
        content = json.dumps(message)
        header = f"Content-Length: {len(content)}\r\n\r\n"
        
        try:
            self.sock.sendall((header + content).encode('utf-8'))
            return self.receive_message()
        except Exception as e:
            print(f"Error sending message: {e}", file=sys.stderr)
            return None
    
    def receive_message(self):
        """Receive LSP JSON-RPC response"""
        try:
            # Read headers
            headers = b""
            while b"\r\n\r\n" not in headers:
                chunk = self.sock.recv(1)
                if not chunk:
                    return None
                headers += chunk
            
            # Parse Content-Length
            header_str = headers.decode('utf-8')
            content_length = 0
            for line in header_str.split('\r\n'):
                if line.startswith('Content-Length:'):
                    content_length = int(line.split(':')[1].strip())
                    break
            
            # Read body
            body = b""
            while len(body) < content_length:
                chunk = self.sock.recv(content_length - len(body))
                if not chunk:
                    return None
                body += chunk
            
            return json.loads(body.decode('utf-8'))
        except socket.timeout:
            print("Timeout waiting for response", file=sys.stderr)
            return None
        except Exception as e:
            print(f"Error receiving message: {e}", file=sys.stderr)
            return None
    
    def initialize(self, project_path):
        """Initialize LSP session"""
        params = {
            "processId": os.getpid(),
            "rootUri": f"file://{project_path}",
            "capabilities": {
                "textDocument": {
                    "completion": {"completionItem": {"snippetSupport": True}},
                    "hover": {"contentFormat": ["markdown", "plaintext"]},
                    "definition": {"linkSupport": True},
                }
            }
        }
        return self.send_message("initialize", params)
    
    def goto_definition(self, file_path, line, character):
        """Get definition location for symbol at position"""
        params = {
            "textDocument": {"uri": f"file://{file_path}"},
            "position": {"line": line, "character": character}
        }
        return self.send_message("textDocument/definition", params)
    
    def hover(self, file_path, line, character):
        """Get hover information for symbol at position"""
        params = {
            "textDocument": {"uri": f"file://{file_path}"},
            "position": {"line": line, "character": character}
        }
        return self.send_message("textDocument/hover", params)
    
    def completion(self, file_path, line, character):
        """Get completion suggestions at position"""
        params = {
            "textDocument": {"uri": f"file://{file_path}"},
            "position": {"line": line, "character": character}
        }
        return self.send_message("textDocument/completion", params)
    
    def workspace_symbols(self, query):
        """Search for symbols in workspace"""
        params = {"query": query}
        return self.send_message("workspace/symbol", params)
    
    def diagnostics(self, file_path):
        """Get diagnostics (errors/warnings) for file"""
        # LSP sends diagnostics via notifications, not requests
        # This is a simplified version that just opens the file
        params = {
            "textDocument": {
                "uri": f"file://{file_path}",
                "languageId": "gdscript",
                "version": 1,
                "text": ""
            }
        }
        return self.send_message("textDocument/didOpen", params)
    
    def close(self):
        """Close connection"""
        if self.sock:
            self.sock.close()


def main():
    parser = argparse.ArgumentParser(description="Godot LSP Client")
    parser.add_argument("--host", default="127.0.0.1", help="LSP server host")
    parser.add_argument("--port", type=int, default=6005, help="LSP server port")
    parser.add_argument("--project-path", required=True, help="Path to Godot project")
    
    subparsers = parser.add_subparsers(dest="command", help="LSP command")
    
    # Definition command
    def_parser = subparsers.add_parser("definition", help="Go to definition")
    def_parser.add_argument("position", help="file:line:char or symbol name")
    
    # Hover command
    hover_parser = subparsers.add_parser("hover", help="Get hover info")
    hover_parser.add_argument("position", help="file:line:char")
    
    # Completion command
    comp_parser = subparsers.add_parser("completion", help="Get completions")
    comp_parser.add_argument("position", help="file:line:char")
    
    # Symbols command
    sym_parser = subparsers.add_parser("symbols", help="Search workspace symbols")
    sym_parser.add_argument("query", help="Symbol query")
    
    # Diagnostics command
    diag_parser = subparsers.add_parser("diagnostics", help="Get diagnostics")
    diag_parser.add_argument("file", nargs="?", help="File path (optional)")
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    # Resolve project path
    project_path = Path(args.project_path).resolve()
    if not (project_path / "project.godot").exists():
        print(f"Error: No project.godot found in {project_path}", file=sys.stderr)
        sys.exit(1)
    
    # Connect to LSP
    client = GodotLSPClient(args.host, args.port)
    if not client.connect():
        sys.exit(1)
    
    # Initialize
    init_response = client.initialize(str(project_path))
    if not init_response:
        print("Failed to initialize LSP session", file=sys.stderr)
        client.close()
        sys.exit(1)
    
    # Execute command
    result = None
    
    if args.command == "definition":
        # Parse position
        if ":" in args.position:
            parts = args.position.split(":")
            file_path = project_path / parts[0]
            line = int(parts[1]) - 1  # LSP uses 0-indexed
            char = int(parts[2]) if len(parts) > 2 else 0
            result = client.goto_definition(str(file_path), line, char)
        else:
            # Search by symbol name first
            symbols = client.workspace_symbols(args.position)
            result = symbols
    
    elif args.command == "hover":
        parts = args.position.split(":")
        file_path = project_path / parts[0]
        line = int(parts[1]) - 1
        char = int(parts[2]) if len(parts) > 2 else 0
        result = client.hover(str(file_path), line, char)
    
    elif args.command == "completion":
        parts = args.position.split(":")
        file_path = project_path / parts[0]
        line = int(parts[1]) - 1
        char = int(parts[2]) if len(parts) > 2 else 0
        result = client.completion(str(file_path), line, char)
    
    elif args.command == "symbols":
        result = client.workspace_symbols(args.query)
    
    elif args.command == "diagnostics":
        if args.file:
            file_path = project_path / args.file
            result = client.diagnostics(str(file_path))
        else:
            result = {"message": "Diagnostics are sent via LSP notifications"}
    
    # Output result
    if result:
        print(json.dumps(result, indent=2))
    
    client.close()


if __name__ == "__main__":
    main()
