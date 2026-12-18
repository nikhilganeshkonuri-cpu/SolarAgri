"""
Agronomic ML Models (Scikit-learn) for SOLAR FARM AI.
Trains lightweight, deterministic RandomForest models on synthetic agronomic profiles
for crop suitability, irrigation priority, and yield estimation.
"""

from __future__ import annotations

import numpy as np
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor


CROP_PROFILES: dict[str, dict] = {
    "Tomato": {
        "soil": ["Loamy", "Sandy Loam"],
        "moisture": (38.0, 58.0),
        "temp": (18.0, 30.0),
        "humidity": (45.0, 75.0),
        "ph": (5.8, 7.0),
        "water_need_l_per_ha": 4200.0,
        "shade_tolerance": "Moderate (thrives under 25-35% agrivoltaic shade in summer)",
        "npk": "N-P-K 10-10-10 early; switch to 8-16-24 during fruiting",
        "days_to_harvest": "65-85 days after transplant",
        "pests": "Aphids, whiteflies, tomato hornworm; use neem oil & sticky traps",
    },
    "Lettuce": {
        "soil": ["Loamy", "Silty", "Sandy Loam"],
        "moisture": (45.0, 70.0),
        "temp": (12.0, 24.0),
        "humidity": (50.0, 80.0),
        "ph": (6.0, 7.0),
        "water_need_l_per_ha": 3200.0,
        "shade_tolerance": "High (ideal under 35-50% solar panel canopy; prevents bolting)",
        "npk": "Nitrogen-rich N-P-K 14-6-8 or composted poultry manure",
        "days_to_harvest": "45-60 days from seeding",
        "pests": "Slugs, downy mildew, aphids; maintain morning drip irrigation only",
    },
    "Spinach": {
        "soil": ["Loamy", "Clay Loam", "Silty"],
        "moisture": (42.0, 68.0),
        "temp": (10.0, 23.0),
        "humidity": (45.0, 75.0),
        "ph": (6.2, 7.5),
        "water_need_l_per_ha": 2800.0,
        "shade_tolerance": "High (40% agrivoltaic shading improves leaf tenderness)",
        "npk": "Balanced nitrogen N-P-K 12-6-6 + iron chelate if pH > 7.2",
        "days_to_harvest": "35-48 days from emergence",
        "pests": "Leaf miners, aphids; deploy yellow sticky cards & neem extract",
    },
    "Bell Pepper": {
        "soil": ["Loamy", "Sandy Loam"],
        "moisture": (40.0, 60.0),
        "temp": (20.0, 31.0),
        "humidity": (45.0, 72.0),
        "ph": (5.8, 6.8),
        "water_need_l_per_ha": 4000.0,
        "shade_tolerance": "Moderate (30% shade cuts sunscald by up to 40%)",
        "npk": "N-P-K 8-12-16 + calcium nitrate to prevent blossom-end rot",
        "days_to_harvest": "70-90 days after transplant",
        "pests": "Thrips, spider mites, pepper weevil; monitor undersides of leaves",
    },
    "Wheat": {
        "soil": ["Loamy", "Clay Loam"],
        "moisture": (28.0, 48.0),
        "temp": (12.0, 26.0),
        "humidity": (35.0, 65.0),
        "ph": (6.0, 7.5),
        "water_need_l_per_ha": 3000.0,
        "shade_tolerance": "Low-Moderate (best in wide-spaced 15-25% solar rows)",
        "npk": "N-P-K 18-12-8 split application at crown root & tillering",
        "days_to_harvest": "110-130 days",
        "pests": "Rust fungi, Hessian fly, aphids; scout weekly at flag-leaf stage",
    },
    "Strawberry": {
        "soil": ["Sandy Loam", "Loamy"],
        "moisture": (44.0, 64.0),
        "temp": (15.0, 26.0),
        "humidity": (50.0, 75.0),
        "ph": (5.5, 6.5),
        "water_need_l_per_ha": 3600.0,
        "shade_tolerance": "High (25-35% shade lowers berry heat stress)",
        "npk": "N-P-K 10-10-15 + potassium sulfate at flowering",
        "days_to_harvest": "60-75 days from planting",
        "pests": "Botrytis gray mold, spider mites; use straw mulch & drip lines",
    },
    "Maize": {
        "soil": ["Loamy", "Sandy Loam", "Clay Loam"],
        "moisture": (35.0, 55.0),
        "temp": (20.0, 34.0),
        "humidity": (40.0, 75.0),
        "ph": (5.8, 7.2),
        "water_need_l_per_ha": 4800.0,
        "shade_tolerance": "Low (requires high-clearance solar panels > 3.5m)",
        "npk": "N-P-K 20-10-10 side-dressed at V6 knee-high stage",
        "days_to_harvest": "90-115 days",
        "pests": "Fall armyworm, corn earworm; scout whorl leaves & apply Bt if needed",
    },
}


class AgronomyMLEngine:
    """Trains and serves Scikit-learn crop suitability & irrigation demand models."""

    def __init__(self) -> None:
        self.crop_names = list(CROP_PROFILES.keys())
        self.crop_clf = RandomForestClassifier(n_estimators=60, random_state=42)
        self.irrigation_reg = RandomForestRegressor(n_estimators=50, random_state=42)
        self._train_models()

    def _train_models(self) -> None:
        rng = np.random.default_rng(42)
        X_crop = []
        y_crop = []
        X_irr = []
        y_irr = []

        for idx, crop in enumerate(self.crop_names):
            prof = CROP_PROFILES[crop]
            for _ in range(90):
                moisture = rng.uniform(prof["moisture"][0] - 4, prof["moisture"][1] + 4)
                temp = rng.uniform(prof["temp"][0] - 3, prof["temp"][1] + 3)
                humidity = rng.uniform(prof["humidity"][0] - 5, prof["humidity"][1] + 5)
                ph = rng.uniform(prof["ph"][0] - 0.3, prof["ph"][1] + 0.3)
                water = rng.uniform(prof["water_need_l_per_ha"] * 0.75, prof["water_need_l_per_ha"] * 1.25)

                X_crop.append([moisture, temp, humidity, ph, water])
                y_crop.append(idx)

                # Irrigation liters/ha recommendation based on moisture deficit & temperature
                target_m = np.mean(prof["moisture"])
                deficit = max(0.0, target_m - moisture)
                irr_demand = deficit * 110.0 + max(0.0, temp - 22.0) * 65.0 + (100.0 - humidity) * 12.0
                X_irr.append([moisture, temp, humidity, target_m])
                y_irr.append(max(200.0, irr_demand))

        self.crop_clf.fit(np.array(X_crop), np.array(y_crop))
        self.irrigation_reg.fit(np.array(X_irr), np.array(y_irr))

    def predict_crop_suitability(
        self,
        crop_name: str,
        soil_type: str,
        soil_moisture: float,
        temperature: float,
        humidity: float,
        ph_value: float,
        available_water: float,
    ) -> tuple[float, list[str], float]:
        features = np.array([[soil_moisture, temperature, humidity, ph_value, available_water]])
        probs = self.crop_clf.predict_proba(features)[0]
        ranked_indices = np.argsort(probs)[::-1]
        top_alternatives = [self.crop_names[i] for i in ranked_indices[:3]]

        # Compute direct agronomic match score for requested crop (or closest profile)
        matched_key = next(
            (k for k in self.crop_names if k.lower() in crop_name.lower() or crop_name.lower() in k.lower()),
            None,
        )
        if matched_key:
            prof = CROP_PROFILES[matched_key]
            target_m = float(np.mean(prof["moisture"]))
            score = 100.0
            if soil_moisture < prof["moisture"][0]:
                score -= min(28.0, (prof["moisture"][0] - soil_moisture) * 1.4)
            elif soil_moisture > prof["moisture"][1]:
                score -= min(20.0, (soil_moisture - prof["moisture"][1]) * 1.1)

            if temperature < prof["temp"][0]:
                score -= min(24.0, (prof["temp"][0] - temperature) * 2.2)
            elif temperature > prof["temp"][1]:
                score -= min(24.0, (temperature - prof["temp"][1]) * 2.2)

            if ph_value < prof["ph"][0] or ph_value > prof["ph"][1]:
                dist = min(abs(ph_value - prof["ph"][0]), abs(ph_value - prof["ph"][1]))
                score -= min(20.0, dist * 14.0)

            if soil_type.lower() not in [s.lower() for s in prof["soil"]]:
                score -= 7.5
            if available_water < prof["water_need_l_per_ha"] * 0.65:
                score -= 12.0

            suitability_score = round(max(18.0, min(98.5, score)), 1)
        else:
            target_m = 45.0
            suitability_score = round(float(np.max(probs) * 100.0 * 0.75 + 22.0), 1)

        recommended_liters_per_ha = float(
            self.irrigation_reg.predict(np.array([[soil_moisture, temperature, humidity, target_m]]))[0]
        )
        return suitability_score, top_alternatives, round(recommended_liters_per_ha, 0)


agronomy_ml = AgronomyMLEngine()
