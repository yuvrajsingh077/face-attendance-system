"""
Face Authentication Attendance System - Backend
Handles face registration, recognition, attendance, delete user
"""

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import face_recognition
import cv2
import numpy as np
import json
import base64
from datetime import datetime
from pathlib import Path
import pickle

app = Flask(__name__)
CORS(app)

# ------------------ PATH CONFIG ------------------
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / 'data'
FACES_DIR = DATA_DIR / 'faces'
ATTENDANCE_DIR = DATA_DIR / 'attendance'
MODELS_DIR = BASE_DIR / 'models'
ENCODINGS_FILE = MODELS_DIR / 'face_encodings.pkl'

for d in [DATA_DIR, FACES_DIR, ATTENDANCE_DIR, MODELS_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# ------------------ MEMORY ------------------
known_face_encodings = []
known_face_names = []

# ------------------ UTILS ------------------

def load_face_encodings():
    global known_face_encodings, known_face_names
    if ENCODINGS_FILE.exists():
        with open(ENCODINGS_FILE, "rb") as f:
            data = pickle.load(f)
            known_face_encodings = data["encodings"]
            known_face_names = data["names"]
        print("Loaded encodings:", len(known_face_names))
    else:
        print("No existing encodings found")


def save_face_encodings():
    with open(ENCODINGS_FILE, "wb") as f:
        pickle.dump({
            "encodings": known_face_encodings,
            "names": known_face_names
        }, f)


def decode_base64_image(base64_string):
    if "," in base64_string:
        base64_string = base64_string.split(",")[1]
    img_data = base64.b64decode(base64_string)
    nparr = np.frombuffer(img_data, np.uint8)
    return cv2.imdecode(nparr, cv2.IMREAD_COLOR)


def check_image_quality(image):
    if image is None:
        return False, "Invalid image"

    h, w = image.shape[:2]
    if h < 200 or w < 200:
        return False, "Image too small"

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    brightness = np.mean(gray)
    if brightness < 40:
        return False, "Too dark"
    if brightness > 220:
        return False, "Too bright"

    blur = cv2.Laplacian(gray, cv2.CV_64F).var()
    if blur < 50:
        return False, "Too blurry"

    faces = face_recognition.face_locations(image)
    if len(faces) == 0:
        return False, "No face detected"
    if len(faces) > 1:
        return False, "Multiple faces detected"

    return True, "OK"

# ------------------ API ------------------

@app.route('/api/register', methods=['POST'])
def register_user():
    try:
        data = request.json
        name = data.get("name", "").strip()
        employee_id = data.get("employee_id", "").strip()
        image_data = data.get("image", "")

        if not name or not employee_id or not image_data:
            return jsonify({"error": "Missing fields"}), 400

        if employee_id in known_face_names:
            return jsonify({"error": "Employee already exists"}), 400

        image = decode_base64_image(image_data)
        valid, msg = check_image_quality(image)
        if not valid:
            return jsonify({"error": msg}), 400

        rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        encs = face_recognition.face_encodings(rgb)
        if len(encs) == 0:
            return jsonify({"error": "Face encoding failed"}), 400

        known_face_encodings.append(encs[0])
        known_face_names.append(employee_id)
        save_face_encodings()

        face_file = f"{employee_id}_{name}.jpg"
        cv2.imwrite(str(FACES_DIR / face_file), image)

        users_file = DATA_DIR / "users.json"
        users = {}
        if users_file.exists():
            users = json.load(open(users_file))

        users[employee_id] = {
            "name": name,
            "employee_id": employee_id,
            "registered_at": datetime.now().isoformat(),
            "face_image": face_file
        }

        json.dump(users, open(users_file, "w"), indent=2)

        return jsonify({"message": "Registered", "name": name}), 200

    except Exception as e:
        print("Register error:", e)
        return jsonify({"error": "Server error"}), 500


@app.route('/api/authenticate', methods=['POST'])
def authenticate_user():
    try:
        data = request.json
        image_data = data.get("image", "")
        action = data.get("action", "punch-in")

        image = decode_base64_image(image_data)
        valid, msg = check_image_quality(image)
        if not valid:
            return jsonify({"error": msg}), 400

        rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        encs = face_recognition.face_encodings(rgb)
        if len(encs) == 0:
            return jsonify({"error": "No face"}), 400

        if len(known_face_encodings) == 0:
            return jsonify({"error": "No users registered"}), 400

        matches = face_recognition.compare_faces(
            known_face_encodings, encs[0], tolerance=0.45
        )
        dists = face_recognition.face_distance(known_face_encodings, encs[0])

        if True not in matches:
            return jsonify({"error": "Face not recognized"}), 401

        idx = np.argmin(dists)
        emp_id = known_face_names[idx]
        confidence = float(1 - dists[idx])

        users = json.load(open(DATA_DIR / "users.json"))
        name = users.get(emp_id, {}).get("name", "Unknown")

        today = datetime.now().strftime("%Y-%m-%d")
        file = ATTENDANCE_DIR / f"{today}.json"
        records = {}

        if file.exists():
            records = json.load(open(file))

        if emp_id not in records:
            records[emp_id] = {"name": name, "records": []}

        records[emp_id]["records"].append({
            "action": action,
            "time": datetime.now().strftime("%H:%M:%S"),
            "confidence": confidence
        })

        json.dump(records, open(file, "w"), indent=2)

        return jsonify({
            "message": "Success",
            "name": name,
            "confidence": confidence
        }), 200

    except Exception as e:
        print("Auth error:", e)
        return jsonify({"error": "Server error"}), 500


@app.route('/api/users', methods=['GET'])
def get_users():
    users_file = DATA_DIR / "users.json"
    if not users_file.exists():
        return jsonify({"users": []}), 200

    users = json.load(open(users_file))
    out = []
    for k, v in users.items():
        out.append({
            "employee_id": k,
            "name": v["name"],
            "registered_at": v["registered_at"]
        })
    return jsonify({"users": out}), 200


@app.route('/api/users/<employee_id>', methods=['DELETE'])
def delete_user(employee_id):
    try:
        users_file = DATA_DIR / "users.json"
        if not users_file.exists():
            return jsonify({"error": "No users"}), 404

        users = json.load(open(users_file))
        if employee_id not in users:
            return jsonify({"error": "User not found"}), 404

        if employee_id in known_face_names:
            i = known_face_names.index(employee_id)
            known_face_names.pop(i)
            known_face_encodings.pop(i)
            save_face_encodings()

        face_img = users[employee_id].get("face_image")
        if face_img:
            p = FACES_DIR / face_img
            if p.exists():
                p.unlink()

        del users[employee_id]
        json.dump(users, open(users_file, "w"), indent=2)

        return jsonify({"message": "User deleted"}), 200

    except Exception as e:
        print("Delete error:", e)
        return jsonify({"error": "Server error"}), 500


@app.route('/api/attendance/<date>', methods=['GET', 'DELETE'])
def manage_attendance(date):
    if request.method == 'GET':
        try:
            file = ATTENDANCE_DIR / f"{date}.json"
            if not file.exists():
                return jsonify({"attendance": {}}), 200
            return jsonify({"attendance": json.load(open(file))}), 200
        except Exception as e:
            print("Attendance error:", e)
            return jsonify({"error": "Failed"}), 500

    if request.method == 'DELETE':
        try:
            file = ATTENDANCE_DIR / f"{date}.json"
            if not file.exists():
                return jsonify({"error": "No attendance record found"}), 404
            
            file.unlink()
            return jsonify({"message": "Attendance deleted"}), 200
        except Exception as e:
            print("Delete attendance error:", e)
            return jsonify({"error": "Failed to delete"}), 500


# -------- FRONTEND --------

@app.route('/')
def index():
    return send_from_directory('../frontend', 'index.html')


@app.route('/<path:path>')
def serve_static(path):
    return send_from_directory('../frontend', path)


# -------- MAIN --------

if __name__ == '__main__':
    load_face_encodings()
    print("Server running on http://localhost:5001")
    app.run(debug=True, host='0.0.0.0', port=5001)
