#!/usr/bin/env python3
"""Demo chatbot server - Restaurant AI Assistant (Flask version for Render)."""
import json
import os
import requests
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS

app = Flask(__name__, static_folder='.', static_url_path='')
CORS(app)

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

@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

@app.route('/api/chat', methods=['POST'])
def chat():
    data = request.json
    messages = data.get('messages', [])
    
    api_messages = [{"role": "system", "content": SYSTEM_PROMPT}] + messages
    
    try:
        resp = requests.post(
            'https://api.groq.com/openai/v1/chat/completions',
            headers={
                'Content-Type': 'application/json',
                'Authorization': f'Bearer {GROQ_API_KEY}'
            },
            json={
                "model": "llama-3.3-70b-versatile",
                "messages": api_messages,
                "max_tokens": 300,
                "temperature": 0.7
            },
            timeout=30
        )
        result = resp.json()
        reply = result['choices'][0]['message']['content']
        return jsonify({"reply": reply})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 8080))
    app.run(host='0.0.0.0', port=port)
