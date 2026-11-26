import time, random, threading
import paho.mqtt.client as mqtt

MQTT_BROKER = "localhost"
MQTT_PORT = 1883
NIM = "2410020043"

TOPIC_SUHU  = f"iot/{2410020043}/sensor/suhu"
TOPIC_RELAY = f"iot/{2410020043}/aktuator/relay"
TOPIC_PWM   = f"iot/{2410020043}/aktuator/pwm"

PIN_RELAY = 26   # GPIO 26
PIN_LED   = 2    # GPIO 2 (PWM)
INTERVAL  = 3    # detik

def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print("[MQTT] Terhubung")
        client.subscribe([(TOPIC_RELAY, 0), (TOPIC_PWM, 0)])
    else:
        print("[MQTT] Gagal, kode:", rc)

def on_message(client, userdata, msg):
    payload = msg.payload.decode().strip()
    print(f"[MQTT] {msg.topic}: {payload}")

    if msg.topic == TOPIC_RELAY:
        if payload.upper() == "ON":
            print(f"[RELAY] GPIO {PIN_RELAY} -> HIGH (ON)")
        elif payload.upper() == "OFF":
            print(f"[RELAY] GPIO {PIN_RELAY} -> LOW (OFF)")
        else:
            print("[RELAY] Perintah tidak dikenal:", payload)

    elif msg.topic == TOPIC_PWM:
        try:
            nilai = int(float(payload))
            nilai = max(0, min(255, nilai))   # batasi 0-255
            persen = round(nilai / 255 * 100)
            print(f"[PWM] GPIO {PIN_LED} duty = {nilai}/255 ({persen}%)")
        except ValueError:
            print("[PWM] Nilai tidak valid:", payload)

def baca_suhu():
    return round(27.0 + random.uniform(-1.5, 1.5), 2)   # simulasi DHT22

def publish_loop(client):
    while True:
        try:
            suhu = baca_suhu()
            client.publish(TOPIC_SUHU, str(suhu))
            print(f"[SENSOR] {TOPIC_SUHU} -> {suhu} °C")
        except Exception as e:
            print("[ERROR]", e)
        time.sleep(INTERVAL)

def main():
    client = mqtt.Client(client_id=f"Python-{NIM}", protocol=mqtt.MQTTv311)
    client.on_connect = on_connect
    client.on_message = on_message
    client.reconnect_delay_set(min_delay=1, max_delay=30)
    client.connect(MQTT_BROKER, MQTT_PORT, keepalive=60)
    client.loop_start()
    time.sleep(1)
    threading.Thread(target=publish_loop, args=(client,), daemon=True).start()
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        client.loop_stop()
        client.disconnect()

if __name__ == "__main__":
    main()