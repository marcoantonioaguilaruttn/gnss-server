

from flask import Flask, request, jsonify
from datetime import datetime
import os

app = Flask(__name__)

ultima_ubicacion = {
    "lat": None,
    "lon": None,
    "timestamp": None
}

@app.route("/", methods=["GET"])
def health_check():
    return jsonify({
        "status": "ok",
        "servicio": "Sistema de rastreo GNSS"
    }), 200


@app.route("/gps", methods=["POST"])
def recibir_gps():
    datos = request.get_json(silent=True)

    if datos is None:
        return jsonify({"error": "Body vacío o no es JSON válido"}), 400

    lat = datos.get("lat")
    lon = datos.get("lon")

    if lat is None or lon is None:
        return jsonify({"error": "Faltan campos 'lat' o 'lon'"}), 400

    try:
        lat = float(lat)
        lon = float(lon)
    except (TypeError, ValueError):
        return jsonify({"error": "'lat' y 'lon' deben ser números"}), 400

    # Validar rangos básicos
    if not (-90 <= lat <= 90) or not (-180 <= lon <= 180):
        return jsonify({"error": "Coordenadas fuera de rango"}), 400

    # Guardar en memoria
    ultima_ubicacion["lat"] = lat
    ultima_ubicacion["lon"] = lon
    ultima_ubicacion["timestamp"] = datetime.utcnow().isoformat() + "Z"

    print(f"[{ultima_ubicacion['timestamp']}] Coordenadas recibidas: lat={lat}, lon={lon}")

    return jsonify({"status": "ok", "lat": lat, "lon": lon}), 200

@app.route("/ubicacion", methods=["GET"])
def obtener_ubicacion():
    return jsonify(ultima_ubicacion), 200

if __name__ == "__main__":
    puerto = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=puerto, debug=False)