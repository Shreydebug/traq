from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import json

app = Flask(__name__)
CORS(app)

UPLOAD_FOLDER = "uploads"
DATA_FILE = "potholes.json"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

if os.path.exists(DATA_FILE):
    with open(DATA_FILE, "r") as f:
        potholes = json.load(f)
else:
    potholes = []

@app.route("/report", methods=["POST"])
def report():
    image = request.files["image"]
    lat = float(request.form["latitude"])
    lon = float(request.form["longitude"])
    track_id = request.form["track_id"]
    conf = request.form["confidence"]

    filename = f"{track_id}.jpg"
    image.save(os.path.join(UPLOAD_FOLDER, filename))

    pothole_data = {
        "id": track_id,
        "lat": lat,
        "lon": lon,
        "confidence": conf,
        "image": filename
    }

    potholes.append(pothole_data)

    with open(DATA_FILE, "w") as f:
        json.dump(potholes, f, indent=4)

    return jsonify({"status": "success"})

@app.route("/potholes", methods=["GET"])
def get_potholes():
    return jsonify(potholes)

app.run(debug=True)