import asyncio
import argparse
import edge_tts
import re

VOCES_MX = {
    "femenina": "es-MX-DaliaNeural",
    "masculina": "es-MX-JorgeNeural"
}

EXPRESIONES = {
    "feliz":   {"rate": "+15%", "pitch": "+5Hz"},
    "triste":  {"rate": "-10%", "pitch": "-10Hz"},
    "enojado": {"rate": "+20%", "pitch": "+10Hz"},
    "calmado": {"rate": "-15%", "pitch": "-5Hz"},
    "susurro": {"rate": "-20%", "pitch": "-15Hz"},
    "neutral": {"rate": "+0%",  "pitch": "+0Hz"}
}

def extraer_expresiones(texto):
    patron = r'\[(\w+)\]'
    expresiones = re.findall(patron, texto.lower())
    texto_limpio = re.sub(patron, '', texto)
    return texto_limpio.strip(), expresiones

async def generar_audio(texto, voz, rate, pitch, salida):
    communicate = edge_tts.Communicate(texto, voz, rate=rate, pitch=pitch)
    await communicate.save(salida)

def main():
    parser = argparse.ArgumentParser(description="Genera voz en espanol de Mexico.")
    parser.add_argument("--texto", required=True)
    parser.add_argument("--voz", default="femenina", choices=["femenina", "masculina"])
    parser.add_argument("--duracion", type=float)
    parser.add_argument("--salida", default="salida.mp3")
    args = parser.parse_args()

    texto_limpio, expresiones = extraer_expresiones(args.texto)
    expr = expresiones[0] if expresiones else "neutral"
    ajustes = EXPRESIONES.get(expr, EXPRESIONES["neutral"])
    rate = ajustes["rate"]
    pitch = ajustes["pitch"]

    if args.duracion:
        palabras = len(texto_limpio.split())
        duracion_estimada = palabras / 3.0
        factor = duracion_estimada / args.duracion
        porcentaje = int((factor - 1) * 100)
        porcentaje = max(-50, min(50, porcentaje))
        rate = f"{porcentaje:+d}%"
        print(f"Ajuste de duracion: rate {rate}")

    voz_id = VOCES_MX[args.voz]
    print(f"Generando audio con voz {voz_id}...")
    asyncio.run(generar_audio(texto_limpio, voz_id, rate, pitch, args.salida))
    print(f"Archivo creado: {args.salida}")

if __name__ == "__main__":
    main()


