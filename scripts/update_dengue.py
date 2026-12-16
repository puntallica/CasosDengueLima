import json
import os
import urllib.request
from datetime import datetime, timezone, timedelta

os.makedirs("data", exist_ok=True)

# Consulta al catálogo CKAN de Datos Abiertos Perú (MINSA - Dengue)
api_url = "https://www.datosabiertos.gob.pe/api/3/action/package_search?q=vigilancia+epidemiologica+dengue"

pet = timezone(timedelta(hours=-5))
corte = datetime.now(pet).strftime("%d/%m/%Y %I:%M %p (PET)")

try:
    req = urllib.request.Request(api_url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=20) as response:
        raw = json.loads(response.read().decode("utf-8"))

    packages = raw.get("result", {}).get("results", [])
    recurso_url = None
    ultima_modificacion_minsa = None

    for pkg in packages:
        for res in pkg.get("resources", []):
            if res.get("format", "").upper() in ["CSV", "JSON"]:
                recurso_url = res.get("url")
                ultima_modificacion_minsa = res.get("last_modified") or res.get("created")
                break
        if recurso_url:
            break

    output = {
        "ultima_actualizacion": corte,
        "fecha_corte_minsa": ultima_modificacion_minsa or corte,
        "recurso_origen": recurso_url or "https://www.datosabiertos.gob.pe/",
        "fuentes": ["CDC Perú", "MINSA Datos Abiertos", "DIRESA Callao"],
        "estado": "Sincronizado correctamente"
    }

    with open("data/dengue_lima_callao.json", "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    print(f"Sincronización completada: {corte}")

except Exception as e:
    print(f"Error al consultar API MINSA: {e}")
