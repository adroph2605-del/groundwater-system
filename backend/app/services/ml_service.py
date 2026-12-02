from ml.predict_quality import predict_water_quality
from ml.predict_geology import predict_geology, geology_available


def _num(payload, key, default):
    v = payload.get(key)
    if v is None or v == "":
        return default
    try:
        return float(v)
    except (TypeError, ValueError):
        return default


def run_prediction(payload: dict) -> dict:
    print("[predict] RECEIVED =", payload)

    quality = predict_water_quality(
        nitrate=_num(payload, "nitrate", 10),
        fluoride=_num(payload, "fluoride", 1.0),
        calcium=_num(payload, "calcium", 50),
        magnesium=_num(payload, "magnesium", 20),
        hco3=_num(payload, "hco3", 100),
        tds=_num(payload, "tds", 500),
        turbidity=_num(payload, "turbidity", 5),
        region=payload.get("region") or "DODOMA-ZONE",
    )

    geo = {"geology_available": False}
    try:
        if geology_available() and payload.get("depth_input"):
            geo = predict_geology(
                depth_input=payload.get("depth_input"),
                sensor_rows=payload.get("sensor_rows"),
            )
        elif geology_available():
            geo = predict_geology()
    except Exception as e:
        print("[predict] geology error:", e)
        geo = {"geology_available": False}

    depth = geo.get("expected_depth") or geo.get("depth")
    formation = geo.get("formation") or geo.get("rock_type")

    # Defaults when geology model is missing
    if depth is None or depth == "" or depth == "—":
        elev = _num(payload, "elevation", None)
        if elev is not None and elev > 1500:
            depth = "60 – 90 metres"
        elif elev is not None and elev > 800:
            depth = "40 – 70 metres"
        else:
            depth = "30 – 60 metres"

    if not formation or formation == "—":
        formation = payload.get("rock_type") or "Fractured / weathered basement (est.)"

    ph = quality["ph"]
    hard = quality["total_hardness"]
    if 6.5 <= ph <= 8.5 and hard < 300:
        potential = "HIGH"
        conf = 82
    elif 6.0 <= ph <= 9.0:
        potential = "MEDIUM"
        conf = 70
    else:
        potential = "LOW"
        conf = 60

    return {
        "water_potential": potential,
        "potential": potential,
        "depth": depth,
        "expected_depth": depth,
        "formation": formation,
        "rock_type": formation,
        "aquifer_potential": potential,
        "expected_yield": "MEDIUM–HIGH" if potential != "LOW" else "LOW",
        "water_quality": quality["water_quality"],
        "ph": quality["ph"],
        "salinity": quality["salinity"],
        "total_hardness": quality["total_hardness"],
        "conductivity": quality["conductivity"],
        "ph_category": quality.get("ph_category"),
        "confidence": conf,
        "recommendation": quality["recommendation"],
        "geology_available": geo.get("geology_available", False),
    }