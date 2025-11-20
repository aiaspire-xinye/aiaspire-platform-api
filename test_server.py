#!/usr/bin/env python3
"""
Simple test server for the AI Aspire Platform API
This is a simplified version without complex dependencies for testing
"""

from http.server import HTTPServer, BaseHTTPRequestHandler
import json
import hashlib
import time
import uuid
from datetime import datetime, timedelta
from urllib.parse import urlparse, parse_qs

# Mock data
USERS = {
    "andrew@aiaspire.com": {
        "id": str(uuid.uuid4()),
        "email": "andrew@aiaspire.com",
        "password": hashlib.sha256("demo123".encode()).hexdigest(),
        "name": "Andrew Ng",
        "role": "LEADERSHIP",
        "companyId": "aiaspire-001",
        "company": {
            "id": "aiaspire-001",
            "name": "AI Aspire",
            "purchasedProducts": ["deeplearning", "chat", "voice"],
            "planType": "enterprise"
        }
    },
    "jane@bain.com": {
        "id": str(uuid.uuid4()),
        "email": "jane@bain.com",
        "password": hashlib.sha256("demo123".encode()).hexdigest(),
        "name": "Jane Smith",
        "role": "EMPLOYEE",
        "companyId": "bain-001",
        "company": {
            "id": "bain-001",
            "name": "Bain & Company",
            "purchasedProducts": ["deeplearning", "chat"],
            "planType": "professional"
        }
    }
}

PRODUCTS = [
    {
        "id": "deeplearning",
        "name": "DeepLearning.AI",
        "description": "AI courses and certifications from Andrew Ng",
        "owner": "DeepLearning.AI",
        "integrationType": "oauth",
        "url": "https://www.deeplearning.ai",
        "isActive": True
    },
    {
        "id": "chat",
        "name": "AI Chat Assistant",
        "description": "Enterprise AI chat solution for customer support",
        "owner": "AI Aspire",
        "integrationType": "api",
        "url": "https://chat.aiaspire.com",
        "isActive": True
    },
    {
        "id": "voice",
        "name": "Voice Interview",
        "description": "AI-powered voice interview platform",
        "owner": "AI Aspire",
        "integrationType": "embedded",
        "url": "https://voice.aiaspire.com",
        "isActive": True
    },
    {
        "id": "analytics",
        "name": "AI Analytics",
        "description": "Advanced analytics and insights platform",
        "owner": "AI Aspire",
        "integrationType": "api",
        "url": "https://analytics.aiaspire.com",
        "isActive": False
    }
]

# Session storage (in memory for testing)
SESSIONS = {}

class APIHandler(BaseHTTPRequestHandler):
    def _set_cors_headers(self):
        """Set CORS headers for all responses"""
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, Authorization')
        self.send_header('Access-Control-Allow-Credentials', 'true')

    def _send_json_response(self, data, status=200):
        """Send JSON response"""
        self.send_response(status)
        self._set_cors_headers()
        self.send_header('Content-type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())

    def do_OPTIONS(self):
        """Handle preflight CORS requests"""
        self.send_response(200)
        self._set_cors_headers()
        self.end_headers()

    def do_GET(self):
        """Handle GET requests"""
        parsed_path = urlparse(self.path)
        path = parsed_path.path

        # API documentation
        if path == '/api/v1/docs' or path == '/':
            self.send_response(200)
            self._set_cors_headers()
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            html = """
            <!DOCTYPE html>
            <html>
            <head>
                <title>AI Aspire Platform API - Test Server</title>
                <style>
                    body { font-family: Arial, sans-serif; max-width: 800px; margin: 0 auto; padding: 20px; }
                    h1 { color: #333; }
                    .endpoint { background: #f5f5f5; padding: 10px; margin: 10px 0; border-radius: 5px; }
                    .method { font-weight: bold; color: #007bff; }
                </style>
            </head>
            <body>
                <h1>AI Aspire Platform API - Test Server</h1>
                <p>This is a simplified test server for development. Running on port 8000.</p>

                <h2>Available Endpoints:</h2>
                <div class="endpoint">
                    <span class="method">POST</span> /api/v1/auth/login - Login with credentials
                </div>
                <div class="endpoint">
                    <span class="method">GET</span> /api/v1/dashboard - Get dashboard data (requires auth)
                </div>
                <div class="endpoint">
                    <span class="method">GET</span> /api/v1/products - Get all products
                </div>
                <div class="endpoint">
                    <span class="method">POST</span> /api/v1/products/{id}/launch - Launch a product
                </div>

                <h2>Demo Credentials:</h2>
                <ul>
                    <li>Leadership: andrew@aiaspire.com / demo123</li>
                    <li>Employee: jane@bain.com / demo123</li>
                </ul>
            </body>
            </html>
            """
            self.wfile.write(html.encode())
            return

        # Dashboard endpoint
        elif path == '/api/v1/dashboard':
            # Check authorization
            auth_header = self.headers.get('Authorization')
            if not auth_header or not auth_header.startswith('Bearer '):
                self._send_json_response({"error": "Unauthorized"}, 401)
                return

            token = auth_header.split(' ')[1]
            if token not in SESSIONS:
                self._send_json_response({"error": "Invalid token"}, 401)
                return

            user_data = SESSIONS[token]
            dashboard_data = {
                "user": {
                    "id": user_data["id"],
                    "email": user_data["email"],
                    "name": user_data["name"],
                    "role": user_data["role"]
                },
                "company": user_data["company"],
                "products": PRODUCTS,
                "stats": {
                    "totalUsers": 150,
                    "activeProducts": 3,
                    "apiCalls": 12500
                }
            }
            self._send_json_response(dashboard_data)

        # Products endpoint
        elif path == '/api/v1/products':
            self._send_json_response(PRODUCTS)

        else:
            self._send_json_response({"error": "Not found"}, 404)

    def do_POST(self):
        """Handle POST requests"""
        parsed_path = urlparse(self.path)
        path = parsed_path.path

        # Read request body
        content_length = int(self.headers.get('Content-Length', 0))
        post_data = self.rfile.read(content_length)

        # Login endpoint
        if path == '/api/v1/auth/login':
            try:
                data = json.loads(post_data)
                email = data.get('email')
                password = data.get('password')

                # Check credentials
                if email in USERS:
                    user = USERS[email]
                    password_hash = hashlib.sha256(password.encode()).hexdigest()
                    if user['password'] == password_hash:
                        # Create session token
                        token = str(uuid.uuid4())
                        SESSIONS[token] = user

                        response = {
                            "access_token": token,
                            "refresh_token": str(uuid.uuid4()),
                            "token_type": "bearer",
                            "expires_in": 1800,
                            "user": {
                                "id": user["id"],
                                "email": user["email"],
                                "name": user["name"],
                                "role": user["role"]
                            }
                        }
                        self._send_json_response(response)
                        return

                self._send_json_response({"error": "Invalid credentials"}, 401)
            except Exception as e:
                self._send_json_response({"error": str(e)}, 400)

        # Product launch endpoint
        elif path.startswith('/api/v1/products/') and path.endswith('/launch'):
            product_id = path.split('/')[-2]
            # Generate JWT token for SSO
            sso_token = str(uuid.uuid4())
            response = {
                "token": sso_token,
                "redirect_url": f"https://partner.com/sso?token={sso_token}",
                "expires_at": (datetime.now() + timedelta(minutes=5)).isoformat()
            }
            self._send_json_response(response)

        else:
            self._send_json_response({"error": "Not found"}, 404)

    def log_message(self, format, *args):
        """Override to reduce logging noise"""
        if '/api/' in args[0]:
            print(f"{self.address_string()} - {args[0]}")

def run_server(port=8001):
    """Run the test server"""
    server_address = ('', port)
    httpd = HTTPServer(server_address, APIHandler)
    print(f"\n🚀 AI Aspire Platform API Test Server")
    print(f"   Running on http://localhost:{port}")
    print(f"   API Docs: http://localhost:{port}/api/v1/docs")
    print(f"\n   Demo credentials:")
    print(f"   - Leadership: andrew@aiaspire.com / demo123")
    print(f"   - Employee: jane@bain.com / demo123")
    print(f"\nPress Ctrl+C to stop the server.\n")

    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down server...")
        httpd.shutdown()

if __name__ == '__main__':
    import sys
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8002
    run_server(port)