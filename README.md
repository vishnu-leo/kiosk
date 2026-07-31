# 💊 Smart Pharmacy Kiosk System

A fully-functional, locally-hosted pharmacy kiosk powered by Artificial Intelligence. It features voice ordering via faster-whisper and NLP processing via sentence-transformers, alongside gesture-based ordering via MediaPipe and OpenCV.

## ✨ Features
1. **Voice Ordering (Speech-to-Text & NLP)**: Accurately converts audio to text and matches fuzzy intents (e.g. "fever tablet") to exact medicines (e.g. "paracetamol").
2. **Gesture Ordering (Computer Vision)**: Detects hand landmarks and counts fingers to add specific medicines to the cart.
3. **Responsive UI**: A clean, modern interface featuring a live cart summary and dynamic grid layout.
4. **Text-to-Speech Feedback**: Confirms additions directly via the browser's built-in text-to-speech functionality.
5. **Completely Local & Free**: Relies entirely on local ML models (Whisper Base, all-MiniLM-L6-v2) for absolute privacy and zero API costs.

---

## 🚀 Setup Instructions

### 1. Prerequisites
- **Python 3.9+** installed on your system.
- A functional **Microphone** and **Webcam**.

### 2. Installation
Open your terminal/command prompt and navigate to this project folder, then run:

```bash
# Install all required Python dependencies
pip install -r requirements.txt
```

---

## 🧪 Testing & Pre-Demo Preparation (VERY IMPORTANT)

Because this uses real local ML models (`faster-whisper` and `sentence-transformers`), **the very first time they are executed, they must download their weights from HuggingFace and load into system memory.** This process takes several seconds up to a minute depending on your internet connection. 

To ensure your live hackathon demo is perfectly smooth and lightning-fast, follow these steps right before presenting:

### Step 1: Start the Server
Open a terminal in the `backend` directory and run the Flask app:
```bash
cd backend
python app.py
```
*(Keep this terminal open)*

### Step 2: Open the Kiosk UI
Double-click `frontend/index.html` to open it in Chrome, Edge, or Firefox.

### Step 3: Cache the Voice Model
1. Click the **"🎤 Voice Order"** button.
2. Allow microphone permissions in your browser.
3. Say "I need a fever tablet".
4. *Wait up to 30-60 seconds*. Observe the terminal—you will see `faster-whisper` and `sentence-transformers` downloading/verifying.
5. Once it completes, you'll hear "Added Paracetamol". **The NLP models are now cached!**

### Step 4: Cache the Gesture Model
1. Click the **"✋ Gesture Order"** button.
2. The webcam light will turn on.
3. Hold up **2 fingers** to the camera steadily.
4. It will process the video. You should hear "Added Dolo 650". **The CV model is now cached!**

### Demo Ready! 🏆
You are now ready. Subsequent clicks to the Voice or Gesture buttons will be practically instantaneous!

---

## 🛠️ Troubleshooting

- **Microphone Denied**: Ensure you granted site permissions in your browser. Since you are running `index.html` locally via `file://`, Chrome normally permits this, but check the little padlock/icon in the URL bar.
- **Port 5000 in Use**: If Flask fails to start because port 5000 is occupied, modify `app.run(debug=True, port=5000)` in `app.py` to use a different port (e.g., `5001`), and update `API_BASE` in `frontend/script.js` accordingly.
- **Images not loading?**: The app uses `via.placeholder.com` for dynamic mock images. An active internet connection is needed for images to render (local offline models still work without internet after caching).
