"""Revisa versions.json, de donde El Mazo saca las actualizaciones. Uso: python validar_versiones.py [--red]

Con --red comprueba además que cada APK exista en su release.
"""

import json
import re
import sys
import urllib.request
from pathlib import Path

ARCHIVO = Path(__file__).resolve().parent.parent / "versions.json"
ORIGENES = ("https://github.com/el-ermitanho/", "https://el-ermitanho.github.io/")


def entero(v) -> bool:
    return isinstance(v, int) and not isinstance(v, bool) and v > 0


def problemas(datos) -> list[str]:
    if not isinstance(datos, dict) or datos.get("schemaVersion") != 1:
        return ["schemaVersion debe ser 1"]
    apps = datos.get("apps")
    if not isinstance(apps, dict) or not apps:
        return ["no hay apps"]
    fallas = []
    for clave, app in apps.items():
        if not isinstance(app, dict):
            fallas.append(f"{clave}: no es un objeto")
            continue
        revisiones = {
            "appId distinto de su clave": app.get("appId") == clave,
            "nombre vacío": bool(app.get("nombre")),
            "versionName vacío": bool(app.get("versionName")),
            "versionCode no es un entero positivo": entero(app.get("versionCode")),
            "minSdk no es un entero positivo": entero(app.get("minSdk")),
            "sha256 inválido": bool(re.fullmatch(r"[0-9a-f]{64}", str(app.get("sha256")))),
            "apkUrl fuera de el-ermitanho": str(app.get("apkUrl")).startswith(ORIGENES),
        }
        fallas += [f"{clave}: {falla}" for falla, bien in revisiones.items() if not bien]
    return fallas


def sin_apk(datos) -> list[str]:
    fallas = []
    for clave, app in datos["apps"].items():
        try:
            urllib.request.urlopen(urllib.request.Request(app["apkUrl"], method="HEAD"), timeout=20).close()
        except OSError as e:
            fallas.append(f"{clave}: no se puede bajar el APK ({e})")
    return fallas


def main() -> int:
    try:
        datos = json.loads(ARCHIVO.read_text(encoding="utf-8"))
    except ValueError as e:
        print(f"versions.json no es JSON válido: {e}")
        return 1
    fallas = problemas(datos)
    if not fallas and "--red" in sys.argv:
        fallas = sin_apk(datos)
    print("\n".join(fallas) or f"versions.json: {len(datos['apps'])} apps, todo bien.")
    return 1 if fallas else 0


if __name__ == "__main__":
    sys.exit(main())
