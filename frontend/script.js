const API_BASE = 'http://127.0.0.1:5000';

let medicines = [];
let selectedIndex = -1;

// DOM
const gridContainer = document.getElementById('medicine-grid');
const searchInput = document.getElementById('search-input');
const cartList = document.getElementById('cart-list');
const totalPriceEl = document.getElementById('total-price');
const voiceBtn = document.getElementById('voice-btn');
const gestureBtn = document.getElementById('gesture-btn');
const statusMsg = document.getElementById('status-msg');

// Modal DOM
const checkoutModal = document.getElementById('checkout-modal');
const modalCartItems = document.getElementById('modal-cart-items');
const modalTotalPrice = document.getElementById('modal-total-price');
const openCheckoutBtn = document.getElementById('open-checkout');
const closeModalBtn = document.getElementById('close-modal');
const buyNowBtn = document.getElementById('buy-now');

// Success Popup DOM
const successPopup = document.getElementById('success-popup');
const closeSuccessBtn = document.getElementById('close-success');

// SPEECH
function speak(text) {
  speechSynthesis.cancel();
  const u = new SpeechSynthesisUtterance(text);
  speechSynthesis.speak(u);
}

// ======================= INIT =======================
async function init() {
  await fetchMedicines();
  await updateCartUI();
}

// ======================= GRID =======================
async function fetchMedicines() {
  const res = await fetch(`${API_BASE}/medicines`);
  medicines = await res.json();
  renderGrid(medicines);
}

function renderGrid(data) {
  gridContainer.innerHTML = '';
  data.forEach((m, idx) => {
    const card = document.createElement('div');
    card.className = `card ${idx === selectedIndex ? 'selected-item' : ''}`;
    // User can click anywhere on the card OR the Add button
    card.onclick = (e) => {
      // Prevent double trigger if clicking the button explicitly
      if(e.target.tagName !== 'BUTTON') {
          addToCart(m.name);
      }
    };

    // Stable fallback Images
    const encName = encodeURIComponent(m.name.toUpperCase());
    const imgSrc = m.image ? m.image : `https://via.placeholder.com/150/fdfdfd/2980b9?text=${encName}&font=roboto`;

    card.innerHTML = `
      <img src="${imgSrc}" alt="${m.name}" onerror="this.src='https://via.placeholder.com/150?text=Medicine'">
      <h3>${m.name}</h3>
      <p>₹${m.price}</p>
      <button class="add-btn" onclick="addToCart('${m.name}')">Add to Cart</button>
    `;
    gridContainer.appendChild(card);
  });
}

// ======================= CART =======================
async function addToCart(name) {
  await fetch(`${API_BASE}/add`, {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({name})
  });
  updateCartUI();
  speak(`Added ${name}`);
}

async function removeFromCart(name) {
  await fetch(`${API_BASE}/remove`, {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({name})
  });
  updateCartUI();
  speak(`Removed ${name}`);
}

async function updateCartUI() {
  const res = await fetch(`${API_BASE}/cart`);
  const data = await res.json();

  cartList.innerHTML = '';
  data.items.forEach(item => {
    const div = document.createElement('div');
    div.className = 'cart-item';

    div.innerHTML = `
      <span>
        ${item.name} 
        <strong style="color:var(--primary-color)">x${item.qty}</strong>
      </span>
      <div>
        ₹${item.price * item.qty}
        <button onclick="removeFromCart('${item.name}')" class="remove-btn">❌</button>
      </div>
    `;

    cartList.appendChild(div);
  });

  totalPriceEl.innerText = `₹${data.total}`;
}

// ======================= GESTURE =======================
gestureBtn.onclick = async () => {
  statusMsg.innerHTML = '<span class="spinner"></span> Gesture AI Active (3s)...';
  
  try {
      const res = await fetch(`${API_BASE}/gesture`);
      const json = await res.json();
    
      if (!json.success || json.action === "timeout") {
        speak("No gesture detected");
        statusMsg.innerText = "No stable gesture detected.";
        return;
      }
    
      const action = json.action;
      statusMsg.innerText = `Gesture Detected: ${action.toUpperCase()}`;
    
      if (action === "select") {
        selectedIndex = (selectedIndex + 1) % medicines.length;
        renderGrid(medicines);
        speak(medicines[selectedIndex].name);
      }
    
      else if (action === "add") {
        if (selectedIndex === -1) selectedIndex = 0;
        addToCart(medicines[selectedIndex].name);
      }
    
      else if (action === "remove") {
        if (selectedIndex !== -1) {
          removeFromCart(medicines[selectedIndex].name);
        }
      }
    
      else if (action === "checkout") {
        openCheckoutModal();
      }
  } catch(e) {
      statusMsg.innerText = "Error connecting to gesture proxy.";
  }
};
// ======================= VOICE =======================
voiceBtn.onclick = async () => {
  try {
      const stream = await navigator.mediaDevices.getUserMedia({audio: true});
      const recorder = new MediaRecorder(stream);
      const chunks = [];
    
      recorder.ondataavailable = e => chunks.push(e.data);
    
      recorder.onstop = async () => {
        statusMsg.innerHTML = '<span class="spinner"></span> Transcribing AI...';
        const blob = new Blob(chunks);
        const fd = new FormData();
        fd.append('audio', blob);
    
        try {
            const res = await fetch(`${API_BASE}/voice`, {method:'POST', body:fd});
            const json = await res.json();
        
            if (json.success) {
              updateCartUI();
        
              if (json.action === "checkout") {
                openCheckoutModal();
                statusMsg.innerText = "Opening checkout.";
              } else if (json.action === "remove") {
                speak(`Removed ${json.matched_medicine}`);
                statusMsg.innerText = `Removed: ${json.matched_medicine}`;
              } else {
                speak(`Added ${json.matched_medicine}`);
                statusMsg.innerText = `Added: ${json.matched_medicine}`;
              }
            } else {
              speak(json.message);
              statusMsg.innerText = json.message;
            }
        } catch(e) {
            statusMsg.innerText = "Transcription failed.";
        }
      };
    
      recorder.start();
      statusMsg.innerText = "🎤 Listening (3s)...";
      setTimeout(()=>recorder.stop(), 3000);
      
  } catch(err) {
      statusMsg.innerText = "Microphone denied.";
  }
};

// ======================= CHECKOUT & MODAL LOGIC =======================
if(openCheckoutBtn) {
    openCheckoutBtn.onclick = () => openCheckoutModal();
}
if(closeModalBtn) {
    closeModalBtn.onclick = () => checkoutModal.style.display = 'none';
}

async function openCheckoutModal() {
    const res = await fetch(`${API_BASE}/cart`);
    const data = await res.json();
    
    if(data.items.length === 0) {
        speak("Cart is empty.");
        return;
    }
    
    modalCartItems.innerHTML = '';
    data.items.forEach(i => {
        modalCartItems.innerHTML += `
            <li>
                <strong>${i.name} (x${i.qty})</strong> 
                <span>₹${i.price * i.qty}</span>
            </li>
        `;
    });
    
    modalTotalPrice.innerText = `₹${data.total}`;
    checkoutModal.style.display = 'flex';
    speak("Please confirm your order.");
}

if(buyNowBtn) {
    buyNowBtn.onclick = async () => {
        statusMsg.innerHTML = '<span class="spinner"></span> Processing transaction...';
        buyNowBtn.disabled = true;
        
        const res = await fetch(`${API_BASE}/checkout`, { method: 'POST' });
        const response = await res.json();
        
        if(response.success) {
            checkoutModal.style.display = 'none';
            
            const rID = "PH" + Math.floor(10000 + Math.random() * 90000);
            const stamp = new Date().toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'});
            
            document.getElementById('order-id').innerText = `Order ID: ${rID}`;
            document.getElementById('order-time').innerText = `Time: ${stamp}`;
            
            successPopup.style.display = 'flex';
            speak("Order Confirmed! Your medicines will be delivered soon.");
            
            await updateCartUI(); 
        }
        
        buyNowBtn.disabled = false;
    };
}

if(closeSuccessBtn) {
    closeSuccessBtn.onclick = () => {
        successPopup.style.display = 'none';
        statusMsg.innerText = "Ready for Next User.";
        selectedIndex = -1;
        renderGrid(medicines);
    };
}

// SEARCH
searchInput.addEventListener('input', e => {
  const term = e.target.value.toLowerCase();
  renderGrid(medicines.filter(m => m.name.toLowerCase().includes(term)));
});

init();
