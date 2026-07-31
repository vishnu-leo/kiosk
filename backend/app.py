from flask import Flask, request, jsonify
from flask_cors import CORS

import nlp
import gesture

app = Flask(__name__)
CORS(app)

cart = []

@app.route('/medicines', methods=['GET'])
def get_medicines():
    return jsonify(nlp.medicines)

@app.route('/voice', methods=['POST'])
def process_voice():
    global cart
    if 'audio' not in request.files:
        return jsonify({"success": False, "error": "No audio"}), 400
        
    audio_file = request.files['audio']
    audio_bytes = audio_file.read()
    
    text = nlp.transcribe_audio(audio_bytes)
    print(f"Heard: {text}")
    
    intent = nlp.detect_intent(text)
    
    if intent == "checkout":
        return jsonify({
            "success": True,
            "action": "checkout"
        })
        
    match_data = nlp.match_medicine(text)
    
    if match_data["confidence"] > 0.70 and "item" in match_data:
        name = match_data["item"]["name"]
    
        if intent == "remove":
            found = False
            for item in list(cart):
                if item["name"].lower() == name.lower():
                    cart.remove(item)
                    found = True

            if found:
                return jsonify({
                    "success": True,
                    "action": "remove",
                    "matched_medicine": name
                })
            else:
                return jsonify({"success": False, "message": "Item not in cart"})
    
        else:
            existing = next((i for i in cart if i["name"] == name), None)
            if existing:
                existing["qty"] += 1
            else:
                item = match_data["item"].copy()
                item["qty"] = 1
                cart.append(item)
    
            return jsonify({
                "success": True,
                "action": "add",
                "matched_medicine": name
            })
    else:
        suggestion_str = " / ".join([s.title() for s in match_data.get("suggestions", [])])
        msg = f"Did you mean: {suggestion_str}?" if suggestion_str else "Could not identify medicine."
        return jsonify({
            "success": False, 
            "message": msg
        })

@app.route('/gesture', methods=['GET'])
def process_gesture():
    result = gesture.detect_gesture_action()

    if result["action"] in ["select", "add", "remove", "checkout"]:
        return jsonify({
            "success": True,
            "action": result["action"]
        })

    return jsonify({"success": False})

@app.route('/add', methods=['POST'])
def add_to_cart():
    data = request.json
    name = data.get('name', '').lower().strip()
    
    medicine = next((m for m in nlp.medicines if m["name"].lower() == name), None)
    if medicine:
        existing = next((i for i in cart if i["name"].lower() == name), None)
        if existing:
            existing["qty"] += 1
        else:
            item = medicine.copy()
            item["qty"] = 1
            cart.append(item)
        return jsonify({"success": True})
        
    return jsonify({"success": False}), 404

@app.route('/remove', methods=['POST'])
def remove_from_cart():
    data = request.json
    name = data.get('name', '').lower()

    global cart
    cart = [i for i in cart if i["name"].lower() != name]
    return jsonify({"success": True})
@app.route('/cart', methods=['GET'])
def get_cart():
    total = sum(i["price"] * i["qty"] for i in cart)
    return jsonify({
        "items": cart,
        "total": total
    })

@app.route('/checkout', methods=['POST'])
def checkout():
    cart.clear()
    return jsonify({"success": True})

if __name__ == '__main__':
    app.run(debug=True, port=5000)
