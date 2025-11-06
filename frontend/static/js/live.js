// Live event handler for toll system
const socket = io();

// State
let stream = null;
let isCapturing = false;
let isStreamMode = false; // New: track if we're using server stream
let stats = {
    detections: 0,
    entries: 0,
    exits: 0,
    revenue: 0
};

// Elements
const video = document.getElementById('video');
const canvas = document.getElementById('canvas');
const ctx = canvas.getContext('2d');
const startCameraBtn = document.getElementById('start-camera');
const stopCameraBtn = document.getElementById('stop-camera');
const captureFrameBtn = document.getElementById('capture-frame');
const gateSelect = document.getElementById('gate-select');
const eventsList = document.getElementById('events-list');
const captureStatus = document.getElementById('capture-status');
const statusDot = document.getElementById('status-dot');
const statusText = document.getElementById('status-text');

// New upload elements
const imageUpload = document.getElementById('image-upload');
const uploadBtn = document.getElementById('upload-btn');
const uploadPreview = document.getElementById('upload-preview');

// Image Upload functionality - Event handler functions
function handleImageUpload(event) {
    const uploadBtnElement = document.getElementById('upload-btn');
    const uploadPreviewElement = document.getElementById('upload-preview');
    
    const file = event.target.files[0];
    if (!file) {
        uploadBtnElement.disabled = true;
        uploadPreviewElement.innerHTML = '';
        return;
    }

    // Check if it's an image
    if (!file.type.startsWith('image/')) {
        showStatus('Please select a valid image file', 'error');
        uploadBtnElement.disabled = true;
        return;
    }

    // Enable upload button
    uploadBtnElement.disabled = false;

    // Show preview
    const reader = new FileReader();
    reader.onload = function(e) {
        uploadPreviewElement.innerHTML = `
            <div>
                <p><strong>Selected Image:</strong> ${file.name} (${(file.size / 1024).toFixed(1)} KB)</p>
                <img src="${e.target.result}" alt="Selected image" />
            </div>
        `;
    };
    reader.readAsDataURL(file);
}

async function uploadImage() {
    console.log('Upload button clicked!');
    
    const gateCode = document.getElementById('gate-select').value;
    const imageUploadElement = document.getElementById('image-upload');
    const uploadBtnElement = document.getElementById('upload-btn');
    const uploadPreviewElement = document.getElementById('upload-preview');
    
    if (!gateCode) {
        alert('Please select a gate first');
        return;
    }

    const file = imageUploadElement.files[0];
    if (!file) {
        alert('Please select an image first');
        return;
    }

    uploadBtnElement.disabled = true;
    uploadBtnElement.textContent = 'Processing...';

    try {
        // Create form data
        const formData = new FormData();
        formData.append('file', file);
        formData.append('gate_code', gateCode);

        // Send to backend
        const response = await fetch('/api/v1/plates/detect', {
            method: 'POST',
            body: formData
        });

        const result = await response.json();
        
        // Debug: Log the full response
        console.log('Detection result:', result);

        if (result.success) {
            showStatus(`✅ Detection Complete! Task ID: ${result.task_id}`, 'success');
            
            // Check if we have actual detections
            const detections = result.detections || [];
            const platesFound = detections.length;
            
            // Add detection info to preview
            if (platesFound > 0) {
                let detectionDetails = '';
                detections.forEach((detection, index) => {
                    detectionDetails += `
                        <div style="margin: 5px 0; padding: 8px; background: rgba(255, 255, 255, 0.8); border-radius: 3px; font-family: monospace;">
                            <strong>Plate ${index + 1}:</strong> ${detection.plate_text}
                            <br><small>Confidence: ${(detection.confidence * 100).toFixed(1)}%</small>
                        </div>
                    `;
                });
                
                uploadPreviewElement.innerHTML += `
                    <div style="margin-top: 15px; padding: 10px; background: rgba(72, 187, 120, 0.1); border-radius: 5px; border: 1px solid #48bb78;">
                        <strong>🎉 SUCCESS! ${platesFound} License Plate(s) Detected!</strong>
                        <br>Gate: ${gateCode}
                        <br>Task ID: ${result.task_id}
                        ${detectionDetails}
                        <br><strong>🚗 Detected license plates are also visible in the "Detection Events" panel →</strong>
                    </div>
                `;
            } else {
                uploadPreviewElement.innerHTML += `
                    <div style="margin-top: 15px; padding: 10px; background: rgba(237, 137, 54, 0.1); border-radius: 5px; border: 1px solid #ed8936;">
                        <strong>⚠️ No License Plates Detected</strong>
                        <br>The image was processed but no valid license plates were found
                        <br>Try uploading a clearer image with visible license plates
                    </div>
                `;
            }
        } else {
            showStatus('❌ Detection failed: ' + (result.detail || 'Unknown error'), 'error');
        }
    } catch (err) {
        console.error('Error uploading image:', err);
        showStatus('❌ Upload failed: ' + err.message, 'error');
    } finally {
        uploadBtnElement.disabled = false;
        uploadBtnElement.textContent = 'Detect Plates in Image';
    }
}

// Socket.IO connection
socket.on('connect', () => {
    console.log('Connected to server');
    updateConnectionStatus(true);
    socket.emit('subscribe_events', {});
});

socket.on('disconnect', () => {
    console.log('Disconnected from server');
    updateConnectionStatus(false);
});

socket.on('detection_event', (data) => {
    console.log('Detection event:', data);
    addEventToList(data);
    updateStats(data);
});

socket.on('subscribed', (data) => {
    console.log('Subscribed to events:', data);
});

// Update connection status
function updateConnectionStatus(connected) {
    if (connected) {
        statusDot.className = 'status-indicator status-connected';
        statusText.textContent = 'Connected';
    } else {
        statusDot.className = 'status-indicator status-disconnected';
        statusText.textContent = 'Disconnected';
    }
}

// Camera controls
startCameraBtn.addEventListener('click', async () => {
    const gateCode = gateSelect.value;
    if (!gateCode) {
        alert('Please select a gate first');
        return;
    }

    // Ask user which mode they want
    const useStreamMode = confirm(
        'Choose camera mode:\n\n' +
        'OK = Server Stream (shows detected plates on video)\n' +
        'Cancel = Local Camera (captures and sends frames)'
    );

    if (useStreamMode) {
        startServerStream(gateCode);
    } else {
        startLocalCamera(gateCode);
    }
});

async function startServerStream(gateCode) {
    try {
        isStreamMode = true;
        
        // Hide video element and show stream image
        const video = document.getElementById('video');
        const streamImg = document.getElementById('stream-img');
        
        video.style.display = 'none';
        streamImg.style.display = 'block';
        
        // Set MJPEG stream source
        streamImg.src = `/api/v1/video/stream?gate_code=${gateCode}&camera_id=0`;
        
        startCameraBtn.disabled = true;
        stopCameraBtn.disabled = false;
        captureFrameBtn.disabled = true; // Not needed in stream mode
        gateSelect.disabled = true;
        
        showStatus('Live stream started - showing ANPR detection in real-time!', 'success');
        
        // Handle stream errors
        streamImg.onerror = function() {
            showStatus('Stream connection failed. Retrying...', 'warning');
            setTimeout(() => {
                streamImg.src = `/api/v1/video/stream?gate_code=${gateCode}&camera_id=0&t=${Date.now()}`;
            }, 2000);
        };
        
        streamImg.onload = function() {
            showStatus('Live stream connected successfully!', 'success');
        };
        
    } catch (err) {
        console.error('Error starting server stream:', err);
        showStatus('Failed to start server stream: ' + err.message, 'error');
        isStreamMode = false;
    }
}

function startTestFeed(gateCode) {
    isStreamMode = true;
    
    // Hide video element and show stream image
    const video = document.getElementById('video');
    const streamImg = document.getElementById('stream-img');
    
    video.style.display = 'none';
    streamImg.style.display = 'block';
    
    // Set stream source to demo mode (same endpoint, will show demo)
    streamImg.src = `/api/v1/video/stream?gate_code=${gateCode}&camera_id=0`;
    
    startCameraBtn.disabled = true;
    stopCameraBtn.disabled = false;
    captureFrameBtn.disabled = true; // Not needed in stream mode
    gateSelect.disabled = true;
    
    showStatus('Demo stream started - showing simulated ANPR detection!', 'info');
}

async function startLocalCamera(gateCode) {
    try {
        isStreamMode = false;
        
        // Hide stream image and show video element
        const video = document.getElementById('video');
        const streamImg = document.getElementById('stream-img');
        
        streamImg.style.display = 'none';
        video.style.display = 'block';
        
        stream = await navigator.mediaDevices.getUserMedia({ 
            video: { 
                width: { ideal: 1280 },
                height: { ideal: 720 }
            } 
        });
        video.srcObject = stream;
        
        startCameraBtn.disabled = true;
        stopCameraBtn.disabled = false;
        captureFrameBtn.disabled = false;
        gateSelect.disabled = true;
        
        // Start auto-capture every 2 seconds
        startAutoCapture();
        
        showStatus('Local camera started - frames will be captured and analyzed', 'success');
    } catch (err) {
        console.error('Error accessing camera:', err);
        showStatus('Failed to access camera: ' + err.message, 'error');
    }
}

stopCameraBtn.addEventListener('click', async () => {
    const video = document.getElementById('video');
    const streamImg = document.getElementById('stream-img');
    
    if (isStreamMode) {
        // Stop server stream
        try {
            await fetch('/api/v1/video/stream/stop', { method: 'POST' });
            streamImg.src = '';
            streamImg.style.display = 'none';
        } catch (err) {
            console.error('Error stopping server stream:', err);
        }
        isStreamMode = false;
    } else {
        // Stop local camera
        if (stream) {
            stream.getTracks().forEach(track => track.stop());
            video.srcObject = null;
            stream = null;
        }
        video.style.display = 'none';
        stopAutoCapture();
    }
    
    startCameraBtn.disabled = false;
    stopCameraBtn.disabled = true;
    captureFrameBtn.disabled = true;
    gateSelect.disabled = false;
    
    showStatus('Camera stopped', 'info');
});

captureFrameBtn.addEventListener('click', () => {
    captureAndSendFrame();
});

// Auto-capture frames
let autoCaptureInterval = null;

function startAutoCapture() {
    autoCaptureInterval = setInterval(() => {
        if (!isCapturing) {
            captureAndSendFrame();
        }
    }, 2000); // Capture every 2 seconds
}

function stopAutoCapture() {
    if (autoCaptureInterval) {
        clearInterval(autoCaptureInterval);
        autoCaptureInterval = null;
    }
}

// Capture frame and send to backend
async function captureAndSendFrame() {
    if (isCapturing || !stream) return;
    
    isCapturing = true;
    const gateCode = gateSelect.value;
    
    try {
        // Set canvas size to video size
        canvas.width = video.videoWidth;
        canvas.height = video.videoHeight;
        
        // Draw video frame to canvas
        ctx.drawImage(video, 0, 0);
        
        // Convert canvas to blob
        const blob = await new Promise(resolve => canvas.toBlob(resolve, 'image/jpeg', 0.95));
        
        // Create form data
        const formData = new FormData();
        formData.append('file', blob, 'frame.jpg');
        formData.append('gate_code', gateCode);
        
        // Send to backend
        const response = await fetch('/api/v1/plates/detect', {
            method: 'POST',
            body: formData
        });
        
        const result = await response.json();
        
        if (result.success) {
            showStatus(`Frame submitted (Task ID: ${result.task_id})`, 'success');
        } else {
            showStatus('Failed to submit frame', 'error');
        }
    } catch (err) {
        console.error('Error capturing frame:', err);
        showStatus('Error: ' + err.message, 'error');
    } finally {
        isCapturing = false;
    }
}

// Add event to list
function addEventToList(event) {
    // Remove "no events" message if present
    const noEvents = eventsList.querySelector('.no-events');
    if (noEvents) {
        noEvents.remove();
    }
    
    const eventDiv = document.createElement('div');
    eventDiv.className = `event-item ${event.event_type.toLowerCase()}`;
    
    let badgeClass = 'badge-entry';
    let badgeText = 'ENTRY';
    
    if (event.event_type === 'trip_closed' || event.event_type === 'EXIT') {
        badgeClass = 'badge-exit';
        badgeText = 'EXIT';
    }
    
    let detailsHtml = `
        <div><strong>Gate:</strong> ${event.gate_code}</div>
        <div><strong>Time:</strong> ${new Date(event.timestamp).toLocaleString()}</div>
    `;
    
    if (event.confidence) {
        detailsHtml += `<div><strong>Confidence:</strong> ${(event.confidence * 100).toFixed(1)}%</div>`;
    }
    
    if (event.fare_amount) {
        detailsHtml += `<div><strong>Fare:</strong> ₹${event.fare_amount.toFixed(2)}</div>`;
    }
    
    if (event.distance_km) {
        detailsHtml += `<div><strong>Distance:</strong> ${event.distance_km.toFixed(1)} km</div>`;
    }
    
    eventDiv.innerHTML = `
        <div class="event-header">
            <span class="plate-text">${event.plate_text}</span>
            <span class="event-badge ${badgeClass}">${badgeText}</span>
        </div>
        <div class="event-details">
            ${detailsHtml}
        </div>
    `;
    
    // Add to top of list
    eventsList.insertBefore(eventDiv, eventsList.firstChild);
    
    // Limit to 50 events
    while (eventsList.children.length > 50) {
        eventsList.removeChild(eventsList.lastChild);
    }
}

// Update statistics
function updateStats(event) {
    stats.detections++;
    document.getElementById('total-detections').textContent = stats.detections;
    
    if (event.event_type === 'trip_open' || event.event_type === 'ENTRY') {
        stats.entries++;
        document.getElementById('total-entries').textContent = stats.entries;
    }
    
    if (event.event_type === 'trip_closed' || event.event_type === 'EXIT') {
        stats.exits++;
        document.getElementById('total-exits').textContent = stats.exits;
        
        if (event.fare_amount) {
            stats.revenue += event.fare_amount;
            document.getElementById('total-revenue').textContent = `₹${stats.revenue.toFixed(2)}`;
        }
    }
}

// Show status message
function showStatus(message, type) {
    const colors = {
        success: '#48bb78',
        error: '#f56565',
        info: '#4299e1'
    };
    
    captureStatus.innerHTML = `
        <div style="padding: 10px; border-radius: 5px; background: ${colors[type]}20; color: ${colors[type]}; margin-top: 10px;">
            ${message}
        </div>
    `;
    
    setTimeout(() => {
        captureStatus.innerHTML = '';
    }, 3000);
}

// Load initial statistics from API
async function loadInitialStats() {
    try {
        const response = await fetch('/api/v1/tolls/summary/daily');
        const data = await response.json();
        
        stats.entries = data.total_trips || 0;
        stats.exits = data.closed_trips || 0;
        stats.revenue = data.total_revenue || 0;
        stats.detections = stats.entries + stats.exits;
        
        document.getElementById('total-detections').textContent = stats.detections;
        document.getElementById('total-entries').textContent = stats.entries;
        document.getElementById('total-exits').textContent = stats.exits;
        document.getElementById('total-revenue').textContent = `₹${stats.revenue.toFixed(2)}`;
    } catch (err) {
        console.error('Error loading stats:', err);
    }
}



// Initialize
document.addEventListener('DOMContentLoaded', () => {
    console.log('DOM loaded, setting up event listeners...');
    
    // Get upload elements
    const imageUploadElement = document.getElementById('image-upload');
    const uploadBtnElement = document.getElementById('upload-btn');
    
    // Check if elements exist
    if (imageUploadElement && uploadBtnElement) {
        // Set up event listeners
        imageUploadElement.addEventListener('change', handleImageUpload);
        uploadBtnElement.addEventListener('click', uploadImage);
        
        console.log('Upload event listeners attached successfully');
    } else {
        console.error('Upload elements not found!', { 
            imageUpload: imageUploadElement, 
            uploadBtn: uploadBtnElement 
        });
    }
    
    // Load initial statistics
    loadInitialStats();
});
