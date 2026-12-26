#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# =====================================================================
#  CONTADOR DE VOTOS  -  cuenta los comentarios de YouTube y escribe
#  resultados.json (votos actuales) e historial.json (evolucion).
#
#  Lo corre solo GitHub Actions (ver .github/workflows/contar.yml).
#  Necesita la variable de entorno YOUTUBE_API_KEY (Secret del repo).
# =====================================================================

import os, re, json, sys
from datetime import datetime, timezone
import urllib.request, urllib.parse

# ---------- ajustes que podes cambiar ----------
MAX_UNIDADES = 9000           # freno para no pasar la cuota diaria (10000)
UN_VOTO_POR_PERSONA = True    # un voto por canal (gana el ultimo)
MAX_HISTORIAL = 300           # cuantos puntos guarda el grafico por episodio
# ------------------------------------------------

API = "https://www.googleapis.com/youtube/v3/commentThreads"
KEY = os.environ.get("YOUTUBE_API_KEY", "").strip()

def pedir(params):
    url = API + "?" + urllib.parse.urlencode(params)
    with urllib.request.urlopen(url, timeout=30) as r:
        return json.load(r)

def codigos_validos(concursantes):
    return { c["codigo"].upper(): c["codigo"] for c in concursantes }

def analizar(texto, validos):
    # devuelve: codigo valido, o "INVALIDO" si parecia voto pero no sirve, o None
    tokens = re.findall(r"\[([^\[\]]{1,12})\]", texto)
    validos_hallados = { t.strip().upper() for t in tokens if t.strip().upper() in validos }
    if len(validos_hallados) == 1:
        return validos[next(iter(validos_hallados))]
    if tokens:                      # habia corchetes pero no un unico codigo valido
        return "INVALIDO"
    return None

def contar_episodio(video_id, concursantes):
    validos = codigos_validos(concursantes)
    tally = { c["codigo"]: 0 for c in concursantes }
    invalidos = 0
    por_persona = {}
    unidades = 0
    page = None
    while True:
        if unidades >= MAX_UNIDADES:
            print("  freno de cuota alcanzado"); break
        params = {"part": "snippet", "videoId": video_id, "maxResults": 100,
                  "order": "time", "textFormat": "plainText", "key": KEY}
        if page: params["pageToken"] = page
        try:
            data = pedir(params)
        except Exception as e:
            print("  error:", e); break
        unidades += 1
        for item in data.get("items", []):
            top = item["snippet"]["topLevelComment"]["snippet"]
            canal = top.get("authorChannelId", {}).get("value", top["authorDisplayName"])
            r = analizar(top["textDisplay"], validos)
            if r == "INVALIDO":
                invalidos += 1
            elif r:
                if UN_VOTO_POR_PERSONA:
                    if canal in por_persona: continue
                    por_persona[canal] = r
                tally[r] += 1
        page = data.get("nextPageToken")
        if not page: break
    total = sum(tally.values())
    print(f"  {total} validos, {invalidos} invalidos, {unidades} llamadas")
    return tally, total, invalidos

def main():
    if not KEY:
        print("FALTA YOUTUBE_API_KEY (configurala como Secret del repo)."); sys.exit(1)

    config = json.load(open("config.json", encoding="utf-8"))
    try: salida = json.load(open("resultados.json", encoding="utf-8"))
    except Exception: salida = {}
    try: historial = json.load(open("historial.json", encoding="utf-8"))
    except Exception: historial = {}

    ahora = datetime.now(timezone.utc).isoformat(timespec="seconds")

    for clave, ep in config["episodios"].items():
        vid = ep.get("video_id", "")
        if not vid or "PEGA_AQUI" in vid:
            print(f"[{clave}] sin video_id, lo salto"); continue
        print(f"[{clave}] contando {vid} ...")
        tally, total, invalidos = contar_episodio(vid, ep["concursantes"])
        salida[clave] = {"total": total, "invalidos": invalidos,
                         "votos": tally, "actualizado": ahora}
        # guardar punto de historial (solo el total y los votos, compacto)
        historial.setdefault(clave, [])
        historial[clave].append({"t": ahora, "total": total, "votos": tally})
        historial[clave] = historial[clave][-MAX_HISTORIAL:]

    json.dump(salida, open("resultados.json","w",encoding="utf-8"), ensure_ascii=False, indent=2)
    json.dump(historial, open("historial.json","w",encoding="utf-8"), ensure_ascii=False)
    print("resultados.json e historial.json actualizados")

if __name__ == "__main__":
    main()
