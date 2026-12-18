"""
OpenCV + Scikit-learn Computer Vision Pipeline for SOLAR FARM AI.
Supports:
1. Intelligent Weed Detection (HSV color segmentation + contour morphology + bounding boxes)
2. Crop Leaf Disease / Health Inspection (chlorosis, necrosis, powdery spot heuristics)
Also generates realistic synthetic sample field/leaf images so users can test CV workflows immediately.
"""

from __future__ import annotations

import base64
import io
from typing import Any

import cv2
import numpy as np
from PIL import Image


def _encode_image_b64(bgr_img: np.ndarray) -> str:
    rgb = cv2.cvtColor(bgr_img, cv2.COLOR_BGR2RGB)
    pil_img = Image.fromarray(rgb)
    buf = io.BytesIO()
    pil_img.save(buf, format="JPEG", quality=85)
    return base64.b64encode(buf.getvalue()).decode("ascii")


def _load_bgr(image_bytes: bytes) -> np.ndarray:
    arr = np.frombuffer(image_bytes, dtype=np.uint8)
    img = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    if img is None:
        raise ValueError("Invalid or unsupported image file.")
    h, w = img.shape[:2]
    max_dim = 720
    if max(h, w) > max_dim:
        scale = max_dim / max(h, w)
        img = cv2.resize(img, (int(w * scale), int(h * scale)))
    return img


def analyze_weeds(image_bytes: bytes) -> dict[str, Any]:
    img = _load_bgr(image_bytes)
    annotated = img.copy()
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)

    # Vegetation mask (broad green spectrum)
    veg_mask = cv2.inRange(hsv, np.array([25, 35, 35]), np.array([92, 255, 255]))
    # Weed-like bright yellow-green / invasive patches (heuristic differentiation from deep crop rows)
    weed_mask = cv2.inRange(hsv, np.array([24, 55, 65]), np.array([48, 255, 255]))
    kernel = np.ones((5, 5), np.uint8)
    weed_mask = cv2.morphologyEx(weed_mask, cv2.MORPH_OPEN, kernel)
    weed_mask = cv2.morphologyEx(weed_mask, cv2.MORPH_CLOSE, kernel)

    contours, _ = cv2.findContours(weed_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    total_pixels = float(img.shape[0] * img.shape[1])
    veg_pixels = float(np.count_nonzero(veg_mask))

    detections: list[dict[str, Any]] = []
    weed_area_sum = 0.0
    h, w = img.shape[:2]

    for idx, cnt in enumerate(sorted(contours, key=cv2.contourArea, reverse=True)):
        area = cv2.contourArea(cnt)
        if area < max(120.0, total_pixels * 0.0018):
            continue
        x, y, bw, bh = cv2.boundingRect(cnt)
        # Skip massive full-canopy blobs that look like uniform crop rows unless fragmented
        if area > total_pixels * 0.45:
            continue

        weed_area_sum += area
        conf = round(min(94.0, 68.0 + (area / total_pixels) * 420.0), 1)
        species_guess = "Broadleaf Weed Cluster" if bw / max(1, bh) > 0.85 else "Narrow-Leaf Grass Weed"
        detections.append(
            {
                "id": len(detections) + 1,
                "label": species_guess,
                "confidence_pct": conf,
                "bbox": {"x": int(x), "y": int(y), "w": int(bw), "h": int(bh)},
                "norm_pos": {"x_pct": round((x + bw / 2) / w * 100, 1), "y_pct": round((y + bh / 2) / h * 100, 1)},
            }
        )
        cv2.rectangle(annotated, (x, y), (x + bw, y + bh), (34, 87, 255), 2)
        cv2.putText(
            annotated,
            f"Weed #{len(detections)} ({conf}%)",
            (x, max(18, y - 6)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.48,
            (34, 87, 255),
            2,
        )
        if len(detections) >= 10:
            break

    weed_pct = round(min(65.0, (weed_area_sum / max(1.0, veg_pixels if veg_pixels > 0 else total_pixels)) * 100.0), 1)
    if not detections:
        weed_pct = round(float(np.count_nonzero(weed_mask)) / total_pixels * 100.0, 1)

    if weed_pct > 18.0:
        action = "High weed pressure detected. Dispatch simulated mechanical rotary-hoe weeding pass in affected coordinates."
        primary = "Moderate-to-High Invasive Weed Density"
    elif weed_pct > 5.0:
        action = "Localized weeds spotted between crop rows. Schedule precision spot-weeding cycle."
        primary = "Low-to-Moderate Inter-Row Weeds"
    else:
        action = "Field canopy appears relatively clean. Continue routine optical scouting."
        primary = "Minimal Weed Presence"

    return {
        "mode": "weed_detection",
        "summary": f"Detected {len(detections)} candidate weed cluster(s) covering ~{weed_pct}% of vegetated area.",
        "primary_label": primary,
        "confidence_pct": round(float(np.mean([d["confidence_pct"] for d in detections])) if detections else 78.5, 1),
        "affected_area_pct": weed_pct,
        "weed_coverage_pct": weed_pct,
        "detections": detections,
        "recommended_action": action,
        "annotated_image_base64": _encode_image_b64(annotated),
        "disclaimer": (
            "Computer-vision weed segmentation uses color/contour heuristics in simulation mode. "
            "Verify crop vs. weed species on-site before dispatching physical mechanical actuators."
        ),
        "is_simulated_hardware": True,
    }


def analyze_crop_disease(image_bytes: bytes) -> dict[str, Any]:
    img = _load_bgr(image_bytes)
    annotated = img.copy()
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)

    # Healthy green foliage
    healthy_mask = cv2.inRange(hsv, np.array([35, 45, 40]), np.array([88, 255, 255]))
    # Yellowing / chlorosis
    chlorosis_mask = cv2.inRange(hsv, np.array([18, 55, 65]), np.array([34, 255, 255]))
    # Brown/dark necrotic spots
    necrosis_mask = cv2.inRange(hsv, np.array([5, 45, 20]), np.array([18, 255, 185]))
    # Pale/powdery spots (low saturation, high brightness)
    powdery_mask = cv2.inRange(hsv, np.array([0, 0, 185]), np.array([180, 48, 255]))

    total_px = float(img.shape[0] * img.shape[1])
    healthy_px = float(np.count_nonzero(healthy_mask))
    chlorosis_px = float(np.count_nonzero(chlorosis_mask))
    necrosis_px = float(np.count_nonzero(necrosis_mask))
    powdery_px = float(np.count_nonzero(powdery_mask))

    foliage_px = max(1.0, healthy_px + chlorosis_px + necrosis_px)
    chlorosis_pct = round(chlorosis_px / foliage_px * 100.0, 1)
    necrosis_pct = round(necrosis_px / foliage_px * 100.0, 1)
    powdery_pct = round(min(45.0, powdery_px / total_px * 100.0), 1)
    affected_pct = round(min(92.0, chlorosis_pct + necrosis_pct), 1)

    # Highlight lesion regions on annotated output
    lesion_mask = cv2.bitwise_or(chlorosis_mask, necrosis_mask)
    lesion_mask = cv2.morphologyEx(lesion_mask, cv2.MORPH_OPEN, np.ones((4, 4), np.uint8))
    contours, _ = cv2.findContours(lesion_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    detections: list[dict[str, Any]] = []
    for cnt in sorted(contours, key=cv2.contourArea, reverse=True):
        area = cv2.contourArea(cnt)
        if area < max(90.0, total_px * 0.0015):
            continue
        x, y, bw, bh = cv2.boundingRect(cnt)
        cv2.rectangle(annotated, (x, y), (x + bw, y + bh), (0, 165, 255), 2)
        detections.append({"bbox": {"x": int(x), "y": int(y), "w": int(bw), "h": int(bh)}, "area_px": int(area)})
        if len(detections) >= 8:
            break

    if necrosis_pct > 12.0:
        primary = "Possible Early/Late Leaf Blight or Necrotic Stress"
        conf = round(min(87.0, 62.0 + necrosis_pct * 0.9), 1)
        action = (
            "Inspect lower leaves for fungal lesions, avoid overhead watering, prune severely spotted foliage, "
            "and consult a local agronomist before applying targeted copper or biological fungicides."
        )
    elif chlorosis_pct > 18.0:
        primary = "Possible Chlorosis (Nitrogen/Iron Deficiency or Moisture Stress)"
        conf = round(min(86.0, 60.0 + chlorosis_pct * 0.8), 1)
        action = (
            "Check soil pH and nitrogen/iron availability; verify drip irrigation uniformity and root drainage."
        )
    elif powdery_pct > 14.0 and healthy_px > total_px * 0.15:
        primary = "Possible Powdery Mildew / Surface Residue"
        conf = 71.5
        action = "Improve canopy airflow, reduce evening humidity, and inspect leaf surfaces closely."
    else:
        primary = "Generally Healthy Canopy (Low Visual Stress)"
        conf = round(min(92.0, 74.0 + (healthy_px / total_px) * 18.0), 1)
        action = "Continue routine scouting and balanced fertigation schedule."

    return {
        "mode": "disease_scouting",
        "summary": (
            f"Visual tissue screen: {chlorosis_pct}% yellowing/chlorosis, "
            f"{necrosis_pct}% dark lesion regions across sampled foliage."
        ),
        "primary_label": primary,
        "confidence_pct": conf,
        "affected_area_pct": affected_pct,
        "weed_coverage_pct": None,
        "detections": detections,
        "recommended_action": action,
        "annotated_image_base64": _encode_image_b64(annotated),
        "disclaimer": (
            "Advisory screen only — NOT a guaranteed laboratory or clinical plant pathology diagnosis. "
            "Confirm symptoms physically or via extension lab testing before chemical treatment."
        ),
        "is_simulated_hardware": True,
    }


def generate_sample_image_bytes(kind: str) -> bytes:
    """Generates a realistic synthetic field or leaf image for instant demo/testing."""
    img = np.zeros((360, 540, 3), dtype=np.uint8)
    if kind == "weed":
        # Rich dark soil background
        img[:] = (36, 52, 68)
        rng = np.random.default_rng(7)
        noise = rng.integers(-10, 11, img.shape, dtype=np.int16)
        img = np.clip(img.astype(np.int16) + noise, 0, 255).astype(np.uint8)
        # Neat dark-green crop rows
        for cx in [120, 270, 420]:
            for cy in range(35, 340, 55):
                cv2.circle(img, (cx, cy), 22, (35, 118, 34), -1)
                cv2.circle(img, (cx - 8, cy - 6), 14, (45, 138, 42), -1)
        # Bright yellow-green weed clusters in inter-row gaps
        for wx, wy, wr in [(195, 95, 22), (190, 235, 26), (345, 160, 24), (70, 270, 19), (475, 120, 20)]:
            cv2.circle(img, (wx, wy), wr, (40, 210, 155), -1)
            cv2.circle(img, (wx + 12, wy + 8), wr - 7, (50, 225, 175), -1)
    else:
        # Leaf disease sample: large green leaf with yellow chlorosis & brown blight spots
        img[:] = (225, 235, 225)
        pts = np.array([[270, 35], [410, 115], [435, 225], [270, 325], [105, 225], [130, 115]], np.int32)
        cv2.fillPoly(img, [pts], (42, 145, 52))
        cv2.line(img, (270, 45), (270, 315), (75, 180, 85), 4)
        # Chlorosis patches (yellowish)
        cv2.ellipse(img, (205, 165), (42, 26), 20, 0, 360, (48, 212, 220), -1)
        cv2.ellipse(img, (335, 215), (36, 22), -15, 0, 360, (52, 205, 215), -1)
        # Necrotic spots (brown)
        for bx, by, br in [(205, 165, 14), (335, 215, 12), (245, 245, 10), (305, 130, 9)]:
            cv2.circle(img, (bx, by), br, (24, 52, 108), -1)

    ok, enc = cv2.imencode(".jpg", img)
    if not ok:
        raise RuntimeError("Failed to generate sample image.")
    return enc.tobytes()
