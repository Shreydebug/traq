# 🚧 Traq — AI-Powered Pothole Detection & Mapping System

## Project scope and technical questions

Independent undergraduate project exploring video-based road damage detection. The prototype combines object detection, temporal tracking and an API-driven visualization pipeline. It is not a validated road-survey system or a deployed service.

Key questions for further evaluation include detection precision and recall on held-out footage, tracking consistency across occlusion and camera motion, and inference throughput on specified hardware. Simulated coordinates demonstrate the mapping workflow only; they do not establish geolocation accuracy. Dataset provenance, training configuration and quantitative evaluation results should be documented before making performance claims.

> An AI-based computer vision system that detects potholes from road footage, tracks individual potholes across video frames, assigns simulated geographic coordinates, and sends detection data to a live web dashboard.

---

## 📌 Overview

**Traq** is a computer vision project designed to demonstrate how AI can be used to identify and map road damage automatically.

The system uses a custom-trained **YOLO object detection model** to detect potholes from video footage. Instead of counting every detection in every frame, the system uses **object tracking** to assign a unique ID to each pothole and prevent the same pothole from being reported repeatedly.

Detected potholes are then sent to a **Flask backend**, where their information is stored and made available to a web dashboard. The dashboard visualizes detected potholes on a map and provides real-time detection notifications.

For the current prototype, GPS coordinates are **simulated** to demonstrate the complete detection-to-mapping pipeline. This can later be replaced with real GPS data from a smartphone or vehicle.

---

## ✨ Features

- 🧠 Custom YOLO pothole detection model
- 🎯 Confidence-based detection filtering
- 🔄 Object tracking across video frames
- 🆔 Unique ID assigned to tracked potholes
- 🚫 Duplicate detection prevention
- 📍 Simulated GPS coordinates
- 📸 Automatic detection frame capture
- 🌐 Flask REST API backend
- 🗺️ Live web-based pothole map
- 🔔 Browser dashboard notifications
- ⚡ Asynchronous server communication using Python threading
- 📊 Real-time FPS and detection statistics
- 🎥 Supports video-based detection
- 📱 Architecture can later be extended to smartphone/vehicle cameras

---

# 🏗️ System Architecture

```text
                    ┌──────────────────────┐
                    │     Road Video       │
                    │  / Camera Stream     │
                    └──────────┬───────────┘
                               │
                               ▼
                    ┌──────────────────────┐
                    │     YOLO Model       │
                    │  Pothole Detection   │
                    └──────────┬───────────┘
                               │
                               ▼
                    ┌──────────────────────┐
                    │  Object Tracking     │
                    │  Unique Pothole IDs  │
                    └──────────┬───────────┘
                               │
                     New Pothole?
                               │
                               ▼
                    ┌──────────────────────┐
                    │  Simulated GPS       │
                    │   Coordinates        │
                    └──────────┬───────────┘
                               │
                               ▼
                    ┌──────────────────────┐
                    │     Flask API        │
                    │      app.py          │
                    └──────────┬───────────┘
                               │
                 ┌─────────────┴─────────────┐
                 ▼                           ▼
        ┌──────────────────┐       ┌──────────────────┐
        │  potholes.json   │       │ Detection Images │
        │    Database      │       │     uploads/     │
        └────────┬─────────┘       └──────────────────┘
                 │
                 ▼
        ┌──────────────────────┐
        │    Web Dashboard     │
        │      index.html      │
        └──────────┬───────────┘
                   │
          ┌────────┴─────────┐
          ▼                  ▼
      🗺️ Map Markers       🔔 Alerts
```
