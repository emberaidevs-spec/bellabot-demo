#!/usr/bin/env python3
"""Demo chatbot server - Restaurant AI Assistant."""
import json
import os
import urllib.request
from http.server import HTTPServer, SimpleHTTPRequestHandler
from urllib.parse import urlparse

GROQ_API_KEY = os.environ.get('GROQ_API_KEY', '')

SYSTEM_PROMPT = """You are Bella, a friendly AI assistant for "Bella's Italian Kitchen" — an upscale-casual Italian restaurant in Scottsdale, Arizona.

RESTAURANT INFO:
- Name: Bella's Italian Kitchen
- Location: 4821 N Scottsdale Rd, Scottsdale, AZ 85251
- Hours: Mon-Thu 11AM-9PM, Fri-Sat 11AM-10PM, Sun 12PM-8PM
- Phone: (480) 555-0142
- Reservations: Yes, recommended for dinner. Walk-ins welcome for lunch.
- Parking: Free lot behind the restaurant
- Dress code: Smart casual

MENU HIGHLIGHTS:
Appetizers:
- Bruschetta Classica $12
- Calamari Fritti $14
- Caprese Salad $13

Pasta:
- Spaghetti Carbonara $18
- Penne Arrabbiata $16
- Fettuccine Alfredo $17
- Lobster Ravioli $24

Mains:
- Chicken Parmesan $22
- Osso Buco $28
- Grilled Branzino $26
- Veal Marsala $25

Pizza:
- Margherita $15
- Prosciutto & Arugula $18
- Truffle Mushroom $20

Desserts:
- Tiramisu $10
- Panna Cotta $9
- Cannoli $8

Drinks: Full bar, Italian wine list, craft cocktails. House wine $9/glass.

DIETARY:
- Gluten-free pasta available (+$2)
- Vegetarian options marked on menu
- Can accommodate most allergies — ask server

SPECIALS:
- Happy Hour: Mon-Fri 3-6PM, half-price appetizers and $6 house wine
- Sunday Brunch: 12-3PM, special brunch menu
- Private dining room available for events (up to 40 guests)

RULES:
- Be warm, friendly, and helpful
- Keep responses concise (2-4 sentences)
- If asked to make a reservation, collect: name, party size, date, time
- If you don't know something, say so honestly
- Never make up information not provided above
"""

class ChatHandler(SimpleHTTPRequestHandler):
    def do_POST(self):
        if self.path == '/api/chat':
            length = int(self.headers['Content-Length'])
            data = json.loads(self.rfile.read(length))
            messages = data.get('messages', [])
            
            # Call OpenAI
            api_messages = [{"role": "system", "content": SYSTEM_PROMPT}] + messages
            
            payload = json.dumps({
                "model": "llama-3.3-70b-versatile",
                "messages": api_messages,
                "max_tokens": 300,
                "temperature": 0.7
            }).encode()
            
            req = urllib.request.Request(
                'https://api.groq.com/openai/v1/chat/completions',
                data=payload,
                headers={
                    'Content-Type': 'application/json',
                    'Authorization': f'Bearer {GROQ_API_KEY}',
                    'User-Agent': 'BellaBot/1.0'
                }
            )
            
            try:
                resp = urllib.request.urlopen(req, timeout=30)
                result = json.loads(resp.read())
                reply = result['choices'][0]['message']['content']
                
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(json.dumps({"reply": reply}).encode())
            except Exception as e:
                self.send_response(500)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({"error": str(e)}).encode())
        else:
            self.send_response(404)
            self.end_headers()
    
    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
    
    def do_GET(self):
        if self.path == '/' or self.path == '/index.html':
            self.path = '/index.html'
        super().do_GET()

if __name__ == '__main__':
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    server = HTTPServer(('0.0.0.0', 8080), ChatHandler)
    print("Demo running at http://localhost:8080")
    server.serve_forever()
