import machine
import network
import utime
import ujson
import ubinascii
from umqtt.simple import MQTTClient
from config import THRESHOLDS, WIFI_SSID, WIFI_PASSWORD, MQTT_SERVER, MQTT_PORT, MQTT_USER, \
    MQTT_PASSWORD, AGGREGATION_INTERVAL, ENABLE_RAW_UPLOAD, RAW_UPLOAD_INTERVAL, RAW_ENDPOINT_URL, RAW_ENDPOINT_TOKEN
from utils.http_client import HTTPClient
from utils.aggregator import Aggregator
from utils.alerts import AlertSystem
from utils.network_utils import NetworkManager
from utils.time_utils import TimeSync
from storage.local_storage import LocalStorage

# ==================================================================
# INICIALIZACIÓN DEL SISTEMA
# ==================================================================
print("\n" + "=" * 40)
print(f"INICIANDO SIMCAL-M v1.0")
print("=" * 40)

# Identificación única del dispositivo
DEVICE_ID = "ESP32-" + ubinascii.hexlify(machine.unique_id()).decode('utf-8')[-6:].upper()
print(f"ID Dispositivo: {DEVICE_ID}")

# Configuración de hardware
LED_PIN = machine.Pin(2, machine.Pin.OUT)  # LED interno (activo bajo)
LED_PIN.value(1)  # Apagar LED al inicio

# ==================================================================
# 1. CONFIGURACIÓN DE SENSORES - VERSIÓN SIMPLIFICADA Y ROBUSTA
# ==================================================================
print("\n[INIT] Cargando sensores...")
sensors = {}

# Importación directa sin dynamic loading
try:
    from sensors.mpu6050 import MPU6050
    sensors["MPU6050"] = MPU6050(22, 21)
    print("  ✅ MPU6050: Inicializado | Pines: SCL=22, SDA=21")
except Exception as e:
    print(f"  ❌ MPU6050: Error - {str(e)}")
    import sys
    sys.print_exception(e)

try:
    from sensors.bme280 import BME280
    sensors["BME280"] = BME280(22, 21)
    print("  ✅ BME280: Inicializado | Pines: SCL=22, SDA=21")
except Exception as e:
    print(f"  ❌ BME280: Error - {str(e)}")
    import sys
    sys.print_exception(e)

# ==================================================================
# 1.1 DIAGNÓSTICO DE CONEXIONES
# ==================================================================
def check_sensor_connection():
    print("\n[DIAG] Verificando conexión de sensores...")
    sensors_ok = True
    
    for name, sensor in sensors.items():
        try:
            print(f"  🔍 Comprobando: {name}...")
            data = sensor.read()
            print(f"    ✅ Lectura exitosa: {data}")
        except OSError as e:
            print(f"    ❌ Error de comunicación: {str(e)}")
            sensors_ok = False
        except Exception as e:
            print(f"    ❌ Error general: {str(e)}")
            sensors_ok = False
    
    if sensors_ok:
        print("  ✅ Todos los sensores responden correctamente")
    else:
        print("  ❌ Problemas detectados en comunicación con sensores")
    
    return sensors_ok

if sensors:
    sensor_connection_ok = check_sensor_connection()
else:
    print("  ⚠️ No se pudo ejecutar diagnóstico - sensores no inicializados")
    
# ==================================================================
# 2. INICIALIZACIÓN DE COMPONENTES DEL SISTEMA
# ==================================================================
print("\n[INIT] Inicializando subsistemas...")

# Gestión de red
network_mgr = NetworkManager(WIFI_SSID, WIFI_PASSWORD)
print("  ✅ NetworkManager: Listo")

# Sincronización de tiempo
time_sync = TimeSync(tz_offset=-3)  # UTC-3 para Argentina/Chile
print("  ✅ TimeSync: Listo")

# Agregación de datos
aggregator = Aggregator(
    buffer_size=AGGREGATION_INTERVAL,
    aggregation_interval=AGGREGATION_INTERVAL
)
print(f"  ✅ Aggregator: Intervalo = {AGGREGATION_INTERVAL}s")

# Sistema de alertas
alert_system = AlertSystem(THRESHOLDS, hysteresis=0.1)
print(f"  ✅ AlertSystem: Umbrales = {len(THRESHOLDS)} configurados")

# Almacenamiento local
local_storage = LocalStorage(filename=f"{DEVICE_ID}.json")
print(f"  ✅ LocalStorage: Archivo = {DEVICE_ID}.json")

# Cliente MQTT
mqtt_client = None
mqtt_connected = False


# ==================================================================
# 3. FUNCIONES AUXILIARES
# ==================================================================
def connect_mqtt():
    """Establece conexión con el broker MQTT"""
    global mqtt_client, mqtt_connected

    try:
        mqtt_client = MQTTClient(
            client_id=DEVICE_ID,
            server=MQTT_SERVER,
            port=MQTT_PORT,
            user=MQTT_USER,
            password=MQTT_PASSWORD,
            keepalive=60
        )
        mqtt_client.connect()
        mqtt_connected = True
        print(f"[MQTT] Conectado a {MQTT_SERVER}:{MQTT_PORT}")
        return True
    except Exception as e:
        print(f"[ERROR] MQTT: {str(e)}")
        mqtt_connected = False
        return False


def publish_data(topic, data):
    """Publica datos en un topic MQTT con manejo de errores"""
    global mqtt_connected

    if not mqtt_connected and not connect_mqtt():
        return False

    try:
        payload = ujson.dumps({
            "device": DEVICE_ID,
            "timestamp": time_sync.get_iso_timestamp(),
            "data": data
        })
        mqtt_client.publish(topic, payload)
        return True
    except Exception as e:
        print(f"[ERROR] Publicación MQTT: {str(e)}")
        mqtt_connected = False
        return False


def upload_to_postgres(data_batch):
    """Envía un lote de datos a PostgreSQL (simulado para ESP32)"""
    success_count = 0
    for record in data_batch:
        topic = "simcal/batch"
        if record['type'] == 'alert':
            topic = f"simcal/{DEVICE_ID}/alerts"

        if publish_data(topic, record):
            success_count += 1

    return success_count == len(data_batch)


# ==================================================================
# 4. BUCLE PRINCIPAL DEL SISTEMA
# ==================================================================
def main():
    global mqtt_connected

    # Estado inicial
    last_raw_upload_time = utime.time()
    last_upload_time = utime.time()
    last_aggregation_time = utime.time()
    cycle_count = 0

    # Inicializar componentes para datos crudos
    if ENABLE_RAW_UPLOAD:
        http_client = HTTPClient(RAW_ENDPOINT_URL, RAW_ENDPOINT_TOKEN)
        raw_storage = LocalStorage(filename=f"raw_{DEVICE_ID}.json")
        print("  ✅ HTTPClient: Habilitado para envío de datos crudos")
        print(f"  ✅ RawStorage: Archivo = raw_{DEVICE_ID}.json")

    # Conectar a WiFi
    if not network_mgr.connect():
        print("[MODO] Operando en modo offline")

    # Sincronizar tiempo si hay conexión
    if network_mgr.wifi.isconnected():
        time_sync.sync()

#     # Conectar a MQTT si está configurado
#     if MQTT_SERVER:
#         mqtt_connected = connect_mqtt()

    print("\n[INICIO] Entrando en bucle principal...")
    LED_PIN.value(0)  # Encender LED indicador de operación

    while True:
        cycle_start = utime.ticks_ms()
        cycle_count += 1
        timestamp = utime.time()

        # ----------------------------------------------------------
        # 4.1 LECTURA DE SENSORES
        # ----------------------------------------------------------
        sensor_readings = {}
        for name, sensor in sensors.items():
            try:
                LED_PIN.value(0)  # LED encendido durante lectura
                reading = sensor.read()
                sensor_readings[name] = reading
                LED_PIN.value(1)  # LED apagado después de lectura

                # Debug: Mostrar lecturas cada 10 ciclos
                if cycle_count % 10 == 0:
                    print(f"[SENSOR] {name}: {reading}")

            except Exception as e:
                print(f"[ERROR] Sensor {name}: {str(e)}")
                sensor_readings[name] = {}

        # ----------------------------------------------------------
        # 4.2 DETECCIÓN DE ALERTAS
        # ----------------------------------------------------------
        for sensor_name, values in sensor_readings.items():
            if alerts := alert_system.check(sensor_name, values):
                alert_timestamp = time_sync.get_iso_timestamp()

                for alert_msg in alerts:
                    print(f"[ALERTA] {alert_msg}")

                    # Crear registro de alerta
                    alert_record = {
                        "type": "alert",
                        "sensor": sensor_name,
                        "timestamp": alert_timestamp,
                        "message": alert_msg,
                        "values": values
                    }

                    # Guardar localmente
                    local_storage.save(alert_record)

                    # Enviar inmediatamente si hay conexión
                    if mqtt_connected:
                        publish_data(f"simcal/{DEVICE_ID}/alerts", alert_record)

        # ----------------------------------------------------------
        # 4.3 PROCESAMIENTO DE AGREGADOS
        # ----------------------------------------------------------
        for sensor_name, values in sensor_readings.items():
            aggregates = aggregator.add_reading(sensor_name, values)

            # Si se completó un ciclo de agregación
            if aggregates:
                aggregate_timestamp = time_sync.get_iso_timestamp()
                last_aggregation_time = utime.time()

                print(f"[AGREGADOS] {sensor_name}: {aggregates}")

                # Crear registro de agregados
                aggregate_record = {
                    "type": "aggregate",
                    "sensor": sensor_name,
                    "timestamp": aggregate_timestamp,
                    "data": aggregates
                }

                # Guardar localmente
                local_storage.save(aggregate_record)

                # Enviar si hay conexión
                if mqtt_connected:
                    publish_data(f"simcal/{DEVICE_ID}/aggregates", aggregate_record)

        # ----------------------------------------------------------
        # 4.4 SINCRONIZACIÓN CON SERVIDOR
        # ----------------------------------------------------------
        current_time = utime.time()
        if current_time - last_upload_time >= 300:  # Cada 5 minutos
            print("[SYNC] Iniciando sincronización con servidor...")

            # Recuperar todos los datos locales
            with open(local_storage.filename, 'r') as f:
                all_data = ujson.load(f)

            # Intentar enviar
            if all_data and upload_to_postgres(all_data):
                # Vaciar archivo local si se envió con éxito
                with open(local_storage.filename, 'w') as f:
                    ujson.dump([], f)
                print("[SYNC] Datos sincronizados exitosamente")
            else:
                print("[SYNC] Error en sincronización, manteniendo datos locales")

            last_upload_time = current_time

        # ----------------------------------------------------------
        # 4.5 ALMACENAMIENTO DE DATOS CRUDOS
        # ----------------------------------------------------------
        if ENABLE_RAW_UPLOAD:
            raw_record = {
                "type": "raw",
                "timestamp": time_sync.get_iso_timestamp(),
                "sensors": sensor_readings
            }
            raw_storage.save(raw_record)

        # ----------------------------------------------------------
        # 4.6 ENVÍO DE DATOS CRUDOS
        # ----------------------------------------------------------
        if ENABLE_RAW_UPLOAD:
            current_time = utime.time()
            if current_time - last_raw_upload_time >= RAW_UPLOAD_INTERVAL:
                print("[RAW] Iniciando envío de datos crudos...")
                
                # Recuperar todos los datos crudos locales
                with open(raw_storage.filename, 'r') as f:
                    raw_data_batch = ujson.load(f)
                
                # Intentar enviar
                if raw_data_batch and http_client.post("/raw", raw_data_batch):
                    # Vaciar archivo local si se envió con éxito
                    with open(raw_storage.filename, 'w') as f:
                        ujson.dump([], f)
                    print("[RAW] Datos crudos enviados exitosamente")
                else:
                    print("[RAW] Error en envío, manteniendo datos locales")
                
                last_raw_upload_time = current_time

        # ----------------------------------------------------------
        # 4.7 GESTIÓN DE ENERGÍA Y CICLO
        # ----------------------------------------------------------
        # Cálculo del tiempo del ciclo
        cycle_time = utime.ticks_diff(utime.ticks_ms(), cycle_start)

        # Mantener frecuencia de ~1Hz
        sleep_time = max(1000 - cycle_time, 100)  # Mínimo 100ms
        utime.sleep_ms(int(sleep_time))

        # Parpadear LED cada ciclo
        LED_PIN.value(0)
        utime.sleep_ms(50)
        LED_PIN.value(1)

# ==================================================================
# EJECUCIÓN PRINCIPAL CON MANEJO DE ERRORES
# ==================================================================
if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nInterrupción por usuario")
        machine.reset()
    except Exception as e:
        print(f"\n[CRITICAL] Error no manejado: {str(e)}")
        print("Reiniciando en 5 segundos...")
        utime.sleep(5)
        machine.reset()
