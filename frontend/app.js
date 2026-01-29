// Face Authentication Attendance System - Frontend JavaScript

const API_URL = 'http://localhost:5001/api';

let videoStream = null;
let isProcessing = false;
let qualityCheckInterval = null;

// DOM Elements
const videoElement = document.getElementById('videoElement');
const overlayCanvas = document.getElementById('overlayCanvas');
const ctx = overlayCanvas.getContext('2d');

const startCameraBtn = document.getElementById('startCameraBtn');
const registerBtn = document.getElementById('registerBtn');
const punchInBtn = document.getElementById('punchInBtn');
const punchOutBtn = document.getElementById('punchOutBtn');

const statusIndicator = document.getElementById('statusIndicator');
const statusText = document.getElementById('statusText');

// INIT
document.addEventListener('DOMContentLoaded', () => {
    loadUsers();
    loadTodayAttendance();
    setupEventListeners();
    setInterval(loadTodayAttendance, 30000);
});

function setupEventListeners() {
    startCameraBtn.addEventListener('click', toggleCamera);
    registerBtn.addEventListener('click', registerUser);
    punchInBtn.addEventListener('click', () => markAttendance('punch-in'));
    punchOutBtn.addEventListener('click', () => markAttendance('punch-out'));

    videoElement.addEventListener('loadedmetadata', () => {
        overlayCanvas.width = videoElement.videoWidth;
        overlayCanvas.height = videoElement.videoHeight;
    });
}

// ---------------- CAMERA ----------------

async function toggleCamera() {
    if (videoStream) stopCamera();
    else await startCamera();
}

async function startCamera() {
    try {
        const constraints = { video: { facingMode: 'user' } };
        videoStream = await navigator.mediaDevices.getUserMedia(constraints);
        videoElement.srcObject = videoStream;

        updateStatus(true, 'Camera Active');
        startCameraBtn.textContent = 'Stop Camera';
        startCameraBtn.className = 'btn-danger';

        registerBtn.disabled = false;
        punchInBtn.disabled = false;
        punchOutBtn.disabled = false;

        startQualityChecks();

    } catch (err) {
        console.error(err);
        updateStatus(false, 'Camera Error');
        showAlert('registerAlert', 'error', 'Camera permission denied');
    }
}

function stopCamera() {
    videoStream.getTracks().forEach(t => t.stop());
    videoStream = null;
    videoElement.srcObject = null;

    updateStatus(false, 'Camera Inactive');
    startCameraBtn.textContent = 'Start Camera';
    startCameraBtn.className = 'btn-primary';

    registerBtn.disabled = true;
    punchInBtn.disabled = true;
    punchOutBtn.disabled = true;

    if (qualityCheckInterval) clearInterval(qualityCheckInterval);
}

// ---------------- QUALITY CHECK ----------------

function startQualityChecks() {
    qualityCheckInterval = setInterval(checkImageQuality, 600);
}

function checkImageQuality() {
    if (!videoElement.videoWidth) return;

    const canvas = document.createElement('canvas');
    canvas.width = videoElement.videoWidth;
    canvas.height = videoElement.videoHeight;
    const c = canvas.getContext('2d');
    c.drawImage(videoElement, 0, 0);

    const img = c.getImageData(0, 0, canvas.width, canvas.height).data;

    let brightness = 0;
    for (let i = 0; i < img.length; i += 4)
        brightness += (img[i] + img[i + 1] + img[i + 2]) / 3;

    brightness /= (img.length / 4);

    const b = document.getElementById('brightnessValue');
    if (brightness < 40 || brightness > 220) {
        b.textContent = 'Bad';
        b.className = 'quality-value quality-poor';
    } else {
        b.textContent = 'Good';
        b.className = 'quality-value quality-good';
    }

    document.getElementById('sharpnessValue').textContent = 'OK';
    document.getElementById('faceDetectedValue').textContent = 'Checking...';
}

// ---------------- UTILS ----------------

function captureFrame() {
    const canvas = document.createElement('canvas');
    canvas.width = videoElement.videoWidth;
    canvas.height = videoElement.videoHeight;
    canvas.getContext('2d').drawImage(videoElement, 0, 0);
    return canvas.toDataURL('image/jpeg', 0.9);
}

function updateStatus(active, text) {
    statusIndicator.className = active
        ? 'status-indicator status-active'
        : 'status-indicator status-inactive';
    statusText.textContent = text;
}

function showAlert(id, type, msg) {
    const el = document.getElementById(id);
    el.className = `alert alert-${type}`;
    el.textContent = msg;
    el.style.display = 'block';
    setTimeout(() => el.style.display = 'none', 4000);
}

// ---------------- REGISTER ----------------

async function registerUser() {
    if (isProcessing) return;

    const name = document.getElementById('userName').value.trim();
    const empId = document.getElementById('employeeId').value.trim();

    if (!name || !empId) {
        showAlert('registerAlert', 'error', 'Fill all fields');
        return;
    }

    isProcessing = true;
    const image = captureFrame();

    try {
        const res = await fetch(`${API_URL}/register`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ name, employee_id: empId, image })
        });

        const data = await res.json();

        if (res.ok) {
            showAlert('registerAlert', 'success', 'User Registered');
            document.getElementById('userName').value = '';
            document.getElementById('employeeId').value = '';
            loadUsers();
        } else {
            showAlert('registerAlert', 'error', data.error);
        }

    } catch (e) {
        console.error(e);
        showAlert('registerAlert', 'error', 'Server error');
    }

    isProcessing = false;
}

// ---------------- ATTENDANCE ----------------

async function markAttendance(action) {
    if (isProcessing) return;

    isProcessing = true;
    const image = captureFrame();

    try {
        const res = await fetch(`${API_URL}/authenticate`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ image, action })
        });

        const data = await res.json();

        if (res.ok) {
            showAlert('attendanceAlert', 'success', `${data.name} ${action} OK`);
            loadTodayAttendance();
        } else {
            showAlert('attendanceAlert', 'error', data.error);
        }

    } catch (e) {
        console.error(e);
        showAlert('attendanceAlert', 'error', 'Server error');
    }

    isProcessing = false;
}

// ---------------- USERS ----------------

async function loadUsers() {
    try {
        const res = await fetch(`${API_URL}/users`);
        const data = await res.json();

        const list = document.getElementById('usersList');

        if (!data.users.length) {
            list.innerHTML = '<p>No users</p>';
            return;
        }

        list.innerHTML = data.users.map(u => `
            <div class="user-item">
                <div>
                    <b>${u.name}</b><br>ID: ${u.employee_id}
                </div>
                <button class="delete-btn" onclick="deleteUser('${u.employee_id}')">Delete</button>
            </div>
        `).join('');

    } catch (e) {
        console.error(e);
    }
}

function deleteUser(empId) {
    if (!confirm('Delete user?')) return;

    fetch(`${API_URL}/users/${empId}`, { method: 'DELETE' })
        .then(r => r.json())
        .then(() => loadUsers());
}

// ---------------- ATTENDANCE VIEW ----------------

async function loadTodayAttendance() {
    try {
        const today = new Date().toISOString().split('T')[0];
        const res = await fetch(`${API_URL}/attendance/${today}`);
        const data = await res.json();

        const div = document.getElementById('todayAttendance');

        if (!Object.keys(data.attendance).length) {
            div.innerHTML = '<p>No attendance today</p>';
            return;
        }

        let html = '';
        for (let id in data.attendance) {
            html += `<b>${data.attendance[id].name}</b><br>`;
            data.attendance[id].records.forEach(r => {
                html += `${r.time} - ${r.action}<br>`;
            });
            html += '<hr>';
        }

        div.innerHTML = html;

    } catch (e) {
        console.error(e);
        document.getElementById('todayAttendance').innerText = 'Error loading attendance';
    }
}

async function deleteTodayAttendance() {
    if (!confirm('Are you sure you want to delete ALL attendance records for today? This cannot be undone.')) return;

    try {
        const today = new Date().toISOString().split('T')[0];
        const res = await fetch(`${API_URL}/attendance/${today}`, { method: 'DELETE' });
        const data = await res.json();

        if (res.ok) {
            alert('Attendance records deleted successfully');
            loadTodayAttendance();
        } else {
            alert('Error: ' + data.error);
        }
    } catch (e) {
        console.error(e);
        alert('Failed to delete attendance');
    }
}

async function downloadAttendance() {
    try {
        const today = new Date().toISOString().split('T')[0];
        const res = await fetch(`${API_URL}/attendance/${today}`);
        const data = await res.json();

        if (!data.attendance || Object.keys(data.attendance).length === 0) {
            alert('No attendance records to download');
            return;
        }

        let csv = 'Employee ID,Name,Time,Action,Confidence\n';
        
        for (let id in data.attendance) {
            const user = data.attendance[id];
            user.records.forEach(r => {
                csv += `${id},${user.name},${r.time},${r.action},${r.confidence.toFixed(2)}\n`;
            });
        }

        const blob = new Blob([csv], { type: 'text/csv' });
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `attendance_${today}.csv`;
        a.click();
        window.URL.revokeObjectURL(url);

    } catch (e) {
        console.error(e);
        alert('Failed to download attendance');
    }
}
