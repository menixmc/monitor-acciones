import yfinance as yf
import requests
import time
from datetime import datetime

# ── Configuración ──────────────────────────────────────────
TOKEN   = "8710701648:AAGbJmnpjkljoSgEYWOBIrvyky9OOPjQGsw"
CHAT_ID = "1008711489"

# Porcentaje de variación para disparar alerta
ALERTA_BAJA  = -3.0  # avisa si baja más del 3%
ALERTA_ALTA  =  3.0  # avisa si sube más del 3%

INTERVALO_MINUTOS = 30

ACCIONES = {
    "EC":           "Ecopetrol",
    "ISA.CL":       "ISA",
    "NUTRESA.CL":   "Nutresa",
    "CIB":          "Bancolombia",
    "GRUPOSURA.CL": "Grupo Sura",
    "CELSIA.CL":    "Celsia",
    "TERPEL.CL":    "Terpel",
    "COP=X":        "Dólar (USD/COP)",
}
# ───────────────────────────────────────────────────────────

def enviar_telegram(mensaje):
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    requests.post(url, data={"chat_id": CHAT_ID, "text": mensaje, "parse_mode": "HTML"})

def obtener_precio(ticker):
    datos = yf.Ticker(ticker)
    info  = datos.fast_info
    precio_actual    = info["last_price"]
    precio_anterior  = info["previous_close"]
    variacion        = ((precio_actual - precio_anterior) / precio_anterior) * 100
    return precio_actual, precio_anterior, variacion

def resumen_precios():
    mensaje = f"📊 <b>Resumen de precios</b>\n🕐 {datetime.now().strftime('%d/%m/%Y %H:%M')}\n\n"
    for ticker, nombre in ACCIONES.items():
        try:
            precio, _, variacion = obtener_precio(ticker)
            emoji = "📈" if variacion >= 0 else "📉"
            mensaje += f"{emoji} <b>{nombre}</b>: {precio:,.2f} ({variacion:+.2f}%)\n"
        except:
            mensaje += f"⚠️ <b>{nombre}</b>: sin datos\n"
    enviar_telegram(mensaje)

def verificar_alertas():
    for ticker, nombre in ACCIONES.items():
        try:
            precio, precio_anterior, variacion = obtener_precio(ticker)

            if variacion <= ALERTA_BAJA:
                enviar_telegram(
                    f"🔴 <b>ALERTA BAJA — {nombre}</b>\n"
                    f"Precio actual: <b>{precio:,.2f}</b>\n"
                    f"Precio anterior: {precio_anterior:,.2f}\n"
                    f"Variación: <b>{variacion:+.2f}%</b>\n"
                    f"⬇️ Posible momento de compra"
                )
            elif variacion >= ALERTA_ALTA:
                enviar_telegram(
                    f"🟢 <b>ALERTA ALTA — {nombre}</b>\n"
                    f"Precio actual: <b>{precio:,.2f}</b>\n"
                    f"Precio anterior: {precio_anterior:,.2f}\n"
                    f"Variación: <b>{variacion:+.2f}%</b>\n"
                    f"⬆️ Posible momento de venta"
                )
        except Exception as e:
            print(f"Error con {ticker}: {e}")

# ── Inicio ─────────────────────────────────────────────────
print("🤖 Monitor iniciado...")
enviar_telegram("🤖 <b>Monitor de acciones iniciado</b>\nVerificando cada 30 minutos.\nUmbral de alerta: ±3%")

resumen_precios()  # resumen inmediato al arrancar

while True:
    print(f"[{datetime.now().strftime('%H:%M')}] Verificando alertas...")
    verificar_alertas()
    time.sleep(INTERVALO_MINUTOS * 60)
    resumen_precios()  # resumen cada 30 minutos