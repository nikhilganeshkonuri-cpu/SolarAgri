"""
AgriSmart AI Assistant & 9-Point Crop Advisory Service.
Supports optional OpenAI / Gemini LLM integration when API keys are set,
with a rich rule-based + Scikit-learn ML fallback that works 100% offline/free.
"""

from __future__ import annotations

import httpx

from app.core.config import settings
from app.ml.agronomy_ml import CROP_PROFILES, agronomy_ml
from app.schemas.farm import AdvisoryInput, AdvisoryReportOut


ADVISORY_DISCLAIMER = (
    "Advisory Guidance Only: Recommendations and any image-based disease screens are "
    "decision-support estimates, not guaranteed diagnoses. Verify soil tests and severe "
    "plant symptoms locally before applying agrochemicals."
)


def _match_crop_profile(crop_name: str) -> tuple[str, dict]:
    for key, prof in CROP_PROFILES.items():
        if key.lower() in crop_name.lower() or crop_name.lower() in key.lower():
            return key, prof
    return crop_name.title(), {
        "soil": ["Loamy", "Sandy Loam"],
        "moisture": (35.0, 58.0),
        "temp": (16.0, 30.0),
        "humidity": (40.0, 75.0),
        "ph": (6.0, 7.2),
        "water_need_l_per_ha": 3600.0,
        "shade_tolerance": "Moderate (25-35% agrivoltaic shade reduces peak midday heat stress)",
        "npk": "Balanced N-P-K 10-10-10 basal + organic compost top-dress",
        "days_to_harvest": "65-95 days depending on cultivar",
        "pests": "Scout weekly for aphids, mites, and foliar fungal spots; prioritize IPM",
    }


def generate_structured_advisory(
    data: AdvisoryInput,
    disease_context: str | None = None,
) -> AdvisoryReportOut:
    score, alternatives, irr_liters_ha = agronomy_ml.predict_crop_suitability(
        crop_name=data.crop_name,
        soil_type=data.soil_type,
        soil_moisture=data.soil_moisture,
        temperature=data.temperature,
        humidity=data.humidity,
        ph_value=data.ph_value,
        available_water=data.available_water,
    )
    matched_name, prof = _match_crop_profile(data.crop_name)

    if score >= 80:
        verdict = "Highly Suitable"
    elif score >= 62:
        verdict = "Moderately Suitable (Adjustments Recommended)"
    else:
        verdict = "Challenging Conditions (Consider Mitigation or Alternatives)"

    # 1. Crop suitability
    crop_suitability = (
        f"{matched_name} scores {score}/100 ({verdict}) for {data.soil_type} soil in {data.location} ({data.season}). "
        f"Agrivoltaic note: {prof['shade_tolerance']}. "
        f"Top ML-matched crops for these readings: {', '.join(alternatives)}."
    )

    # 2. Irrigation recommendation
    m_low, m_high = prof["moisture"]
    if data.soil_moisture < m_low:
        irr_status = "Soil is drier than optimal"
        irr_action = f"Run solar drip irrigation (~{int(irr_liters_ha):,} L/ha) in early morning (05:30-08:00) to minimize evaporation."
    elif data.soil_moisture > m_high:
        irr_status = "Soil moisture is above target"
        irr_action = "Pause irrigation for 24-36 hours and verify root-zone drainage to prevent root rot."
    else:
        irr_status = "Soil moisture is within the optimal window"
        irr_action = f"Maintain light pulse drip (~{int(irr_liters_ha * 0.65):,} L/ha) only when moisture nears {m_low}%."

    water_note = (
        f"Available water ({data.available_water:,.0f} L/day) is sufficient."
        if data.available_water >= prof["water_need_l_per_ha"] * 0.7
        else f"Available water ({data.available_water:,.0f} L/day) is tight — prioritize mulching & panel-shaded drip lines."
    )
    irrigation_recommendation = f"{irr_status} ({data.soil_moisture}% vs target {m_low}-{m_high}%). {irr_action} {water_note}"

    # 3. Soil health
    ph_low, ph_high = prof["ph"]
    if data.ph_value < ph_low:
        ph_advice = f"pH {data.ph_value} is slightly acidic (target {ph_low}-{ph_high}); incorporate agricultural lime or wood ash gradually."
    elif data.ph_value > ph_high:
        ph_advice = f"pH {data.ph_value} is slightly alkaline (target {ph_low}-{ph_high}); add elemental sulfur or acidic compost."
    else:
        ph_advice = f"Soil pH ({data.ph_value}) is well-balanced for nutrient uptake ({ph_low}-{ph_high})."
    soil_health_recommendation = (
        f"{ph_advice} For {data.soil_type} soil, maintain 3-5% organic matter with cover crops or vermicompost to boost moisture retention."
    )

    # 4. Fertilizer guidance
    fertilizer_guidance = (
        f"Recommended program: {prof['npk']}. Split applications via solar fertigation reduce leaching by ~20-30%. "
        "Confirm exact N-P-K dosages with a seasonal soil lab test."
    )

    # 5. Weather advice
    if data.temperature > prof["temp"][1]:
        weather_advice = (
            f"Temperature ({data.temperature}°C) exceeds ideal upper bound ({prof['temp'][1]}°C). "
            "Set agrivoltaic solar panels to partial-shade tracking (35-45% canopy cover) during 11:30-15:30 to cool leaves by 2-4°C."
        )
    elif data.temperature < prof["temp"][0]:
        weather_advice = (
            f"Cool temperature ({data.temperature}°C vs target {prof['temp'][0]}-{prof['temp'][1]}°C). "
            "Tilt panels steeper for maximum morning sunlight penetration and irrigate mid-morning only."
        )
    else:
        weather_advice = (
            f"Current temperature ({data.temperature}°C) and humidity ({data.humidity}%) are favorable for {data.season} growth. "
            "Monitor humidity spikes >80% which increase fungal pressure."
        )

    # 6. Disease identification
    if disease_context:
        disease_identification = (
            f"Latest image inspection note: {disease_context}. Remember this visual screen is a preliminary indicator, "
            "not a guaranteed diagnosis — verify leaf undersides and confirm locally before spraying."
        )
    else:
        humidity_risk = (
            "Elevated humidity (>75%) can encourage foliar fungi (blight/mildew); keep foliage dry with sub-canopy drip lines."
            if data.humidity > 75
            else "No leaf image uploaded yet. Upload a close-up leaf photo in Crop Scouting or Advisory for a visual tissue screen."
        )
        disease_identification = humidity_risk

    # 7. Crop growth monitoring
    crop_growth_monitoring = (
        f"Track weekly canopy vigor, stem thickness, and PAR light under solar arrays. "
        f"Deploy the autonomous scouting robot every 3 days to log uniform growth across shaded vs. open rows."
    )

    # 8. Pest management
    pest_management = (
        f"Common pests for {matched_name}: {prof['pests']}. "
        "Prioritize Integrated Pest Management (beneficial insects, pheromone traps, targeted organic sprays) before broad chemicals."
    )

    # 9. Harvest readiness
    harvest_readiness = (
        f"Typical window for {matched_name}: {prof['days_to_harvest']}. "
        "Check firmness, uniform color break, and morning Brix/sugar levels; schedule harvest in cool early hours to preserve shelf life."
    )

    engine_mode = "llm_api" if (settings.OPENAI_API_KEY or settings.GEMINI_API_KEY) else "rule_based_ml"

    return AdvisoryReportOut(
        suitability_score=score,
        suitability_verdict=verdict,
        recommended_alternatives=alternatives,
        crop_suitability=crop_suitability,
        irrigation_recommendation=irrigation_recommendation,
        soil_health_recommendation=soil_health_recommendation,
        fertilizer_guidance=fertilizer_guidance,
        weather_advice=weather_advice,
        disease_identification=disease_identification,
        crop_growth_monitoring=crop_growth_monitoring,
        pest_management=pest_management,
        harvest_readiness=harvest_readiness,
        disclaimer=ADVISORY_DISCLAIMER,
        engine_mode=engine_mode,
    )


def _rule_based_chat_reply(
    question: str,
    data: AdvisoryInput,
    report: AdvisoryReportOut,
    disease_context: str | None = None,
) -> str:
    q = question.lower()
    sections: list[str] = []

    if any(w in q for w in ["water", "irrigat", "dry", "moisture", "drip"]):
        sections.append(f"**Water & Irrigation Plan:** {report.irrigation_recommendation}")
    if any(w in q for w in ["fertil", "npk", "nitrogen", "soil", "ph", "compost", "nutrient"]):
        sections.append(f"**Soil & Fertilizer:** {report.soil_health_recommendation}\n\n{report.fertilizer_guidance}")
    if any(w in q for w in ["disease", "spot", "yellow", "blight", "sick", "leaf", "fung", "pest", "bug", "insect"]):
        sections.append(f"**Crop Health & Pests:** {report.disease_identification}\n\n{report.pest_management}")
    if any(w in q for w in ["solar", "shade", "panel", "weather", "heat", "sun", "temp"]):
        sections.append(f"**Weather & Agrivoltaic Shading:** {report.weather_advice}")
    if any(w in q for w in ["harvest", "pick", "ready", "yield", "grow", "stage"]):
        sections.append(f"**Growth & Harvest:** {report.crop_growth_monitoring}\n\n{report.harvest_readiness}")
    if any(w in q for w in ["plant", "suit", "crop", "best", "recommend", "grow"]):
        sections.append(f"**Crop Suitability ({report.suitability_score}/100):** {report.crop_suitability}")

    if not sections:
        sections = [
            f"Here is a practical summary for **{data.crop_name}** in **{data.soil_type}** soil ({data.location}, {data.season}):",
            f"- **Suitability:** {report.suitability_score}/100 ({report.suitability_verdict}). Alternatives: {', '.join(report.recommended_alternatives)}.",
            f"- **Irrigation:** {report.irrigation_recommendation}",
            f"- **Soil & Fertilizer:** {report.soil_health_recommendation} {report.fertilizer_guidance}",
            f"- **Solar & Weather:** {report.weather_advice}",
        ]
        if disease_context:
            sections.append(f"- **Leaf Image Screen:** {report.disease_identification}")

    sections.append(f"_{ADVISORY_DISCLAIMER}_")
    return "\n\n".join(sections)


async def chat_with_agrismart(
    question: str,
    data: AdvisoryInput,
    disease_context: str | None = None,
) -> tuple[str, str, AdvisoryReportOut]:
    report = generate_structured_advisory(data, disease_context=disease_context)

    system_prompt = (
        "You are AgriSmart AI Assistant inside SOLAR FARM AI, an agrivoltaics & autonomous farming platform. "
        "Reply in practical, simple English for farmers. Ground your advice strictly in the supplied farm readings. "
        "Never present uncertain disease detections or recommendations as guaranteed clinical diagnoses."
    )
    user_context = (
        f"Farm data: Crop={data.crop_name}, Soil={data.soil_type}, Moisture={data.soil_moisture}%, "
        f"Temp={data.temperature}C, Humidity={data.humidity}%, pH={data.ph_value}, "
        f"Location={data.location}, Season={data.season}, AvailableWater={data.available_water} L/day. "
        f"ML Suitability={report.suitability_score}/100 ({report.suitability_verdict}). "
        f"DiseaseImageContext={disease_context or 'None'}.\n\nFarmer question: {question}"
    )

    if settings.OPENAI_API_KEY:
        try:
            async with httpx.AsyncClient(timeout=20.0) as client:
                resp = await client.post(
                    f"{settings.OPENAI_BASE_URL.rstrip('/')}/chat/completions",
                    headers={"Authorization": f"Bearer {settings.OPENAI_API_KEY}"},
                    json={
                        "model": settings.OPENAI_MODEL,
                        "messages": [
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": user_context},
                        ],
                        "temperature": 0.4,
                    },
                )
                resp.raise_for_status()
                content = resp.json()["choices"][0]["message"]["content"]
                return content, "llm_api", report
        except Exception:
            pass

    if settings.GEMINI_API_KEY:
        try:
            url = (
                f"https://generativelanguage.googleapis.com/v1beta/models/"
                f"{settings.GEMINI_MODEL}:generateContent?key={settings.GEMINI_API_KEY}"
            )
            async with httpx.AsyncClient(timeout=20.0) as client:
                resp = await client.post(
                    url,
                    json={
                        "contents": [{"parts": [{"text": f"{system_prompt}\n\n{user_context}"}]}],
                    },
                )
                resp.raise_for_status()
                candidates = resp.json().get("candidates", [])
                if candidates:
                    text = candidates[0]["content"]["parts"][0]["text"]
                    return text, "llm_api", report
        except Exception:
            pass

    fallback_reply = _rule_based_chat_reply(question, data, report, disease_context=disease_context)
    return fallback_reply, "rule_based_ml", report
