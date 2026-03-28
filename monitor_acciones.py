import yfinance as yf
import requests
import time

# ── Configuración ──────────────────────────────────────────
TOKEN    = "8710701648:AAGbJmnpjkljoSgEYWOBIrvyky9OOPjQGsw"
CHAT_ID  = "1008711489"

# Acciones a monitorear con sus umbrales
# "ticker": { "nombre", "alerta_baja", "alerta_alta" }
ACCIONES = {
    "EC": {
        "nombre": "Ecopetrol",
        "alerta_baja": 10.0,   # te avisa si baja de este precio
        "alerta_alta": 13.0    # te avisa si sube de este precio
    },
    "NUTRESA.CL": {
        "nombre": "Nutresa",
        "alerta_baja": 15.0,
        "alerta_alta": 20.0
    },
}

INTERVALO_MINUTOS = 30  # cada cuántos minutos consulta
# ───────────────────────────────────────────────────────────

def enviar_telegram(mensaje):
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    requests.post(url, data={"chat_id": CHAT_ID, "text": mensaje, "parse_mode": "HTML"})

def verificar_acciones():
    for ticker, config in ACCIONES.items():
        try:
            datos = yf.Ticker(ticker)
            precio = datos.fast_info["last_price"]
            nombre = config["nombre"]

            print(f"{nombre} ({ticker}): ${precio:.2f}")

            if precio <= config["alerta_baja"]:
                enviar_telegram(
                    f"📉 <b>{nombre} ({ticker})</b>\n"
                    f"Precio: <b>${precio:.2f}</b>\n"
                    f"⬇️ Bajó del umbral (${config['alerta_baja']}) — posible momento de compra"
                )
            elif precio >= config["alerta_alta"]:
                enviar_telegram(
                    f"📈 <b>{nombre} ({ticker})</b>\n"
                    f"Precio: <b>${precio:.2f}</b>\n"
                    f"⬆️ Subió del umbral (${config['alerta_alta']})"
                )

        except Exception as e:
            print(f"Error con {ticker}: {e}")

print("🤖 Monitor de acciones iniciado...")
enviar_telegram("🤖 <b>Monitor de acciones iniciado</b>\nTe notificaré cuando haya movimientos importantes.")

while True:
    verificar_acciones()
    print(f"Esperando {INTERVALO_MINUTOS} minutos...\n")
    time.sleep(INTERVALO_MINUTOS * 60)