def parse_location(filepath):
    import json
    from datetime import datetime

    try:
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)

        visits = []
        for obj in data.get("timelineObjects", []):
            if "placeVisit" in obj:
                pv = obj["placeVisit"]
                loc = pv.get("location", {})
                duration = pv.get("duration", {})
                
                # Handle missing or invalid data
                try:
                    start = int(duration.get("startTimestampMs", 0))
                    end = int(duration.get("endTimestampMs", 0))
                except (ValueError, TypeError):
                    continue

                # Create visit object with safe gets
                visit = {
                    "place_id": loc.get("placeId", ""),
                    "name": loc.get("name", "Unknown Location"),
                    "address": loc.get("address", ""),
                    "lat": float(loc.get("latitudeE7", 0)) / 1e7,
                    "lng": float(loc.get("longitudeE7", 0)) / 1e7,
                    "start_time": datetime.fromtimestamp(start / 1000.0).isoformat() if start else "",
                    "end_time": datetime.fromtimestamp(end / 1000.0).isoformat() if end else "",
                    "confidence": pv.get("placeConfidence", "UNKNOWN"),
                    "importance": pv.get("placeVisitImportance", "UNKNOWN")
                }
                visits.append(visit)

        return visits
    except json.JSONDecodeError as e:
        print(f"Error decoding JSON: {e}")
        return []
    except Exception as e:
        print(f"Error processing file: {e}")
        return []
