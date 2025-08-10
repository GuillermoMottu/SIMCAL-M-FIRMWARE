# ===================================================
# CONFIGURACIÓN BÁSICA DEL SISTEMA
# ===================================================

# Identificación del dispositivo
DEVICE_NAME = "CNC-Monitor-01"

# Parámetros de agregación
AGGREGATION_INTERVAL = 60  # Segundos entre cálculos de agregados

# ===================================================
# CONFIGURACIÓN DE RED
# ===================================================

# Credenciales WiFi
WIFI_SSID = "POCO F5 Pro"
WIFI_PASSWORD = "12345678"

# Configuración MQTT
MQTT_SERVER = "192.168.1.50"  # IP de la Raspberry Pi
MQTT_PORT = 1883
MQTT_USER = "simcal_user"
MQTT_PASSWORD = "mqtt_pass_secure"

# ===================================================
# CONFIGURACIÓN PARA ENVÍO DE DATOS CRUDOS
# ===================================================

# Habilitar envío de datos crudos
ENABLE_RAW_UPLOAD = True

# Intervalo de envío de datos crudos (segundos)
RAW_UPLOAD_INTERVAL = 30  # 30 segundos

# Endpoint del frontend para recibir datos crudos
RAW_ENDPOINT_URL = "http://192.168.1.100:5000/api/raw-data"

# Token de autenticación (opcional)
RAW_ENDPOINT_TOKEN = "your_auth_token_here"

# # ===================================================
# # SENSORES ACTIVOS (ESPECÍFICO POR DISPOSITIVO)
# # ===================================================
# 
# # Para ESP32 en Protoboard A (Vibración/Temperatura)
# ACTIVE_SENSORS = {
#     "MPU6050": (22, 21),        # Tupla en lugar de diccionario
#     "BME280": (22, 21)           # (scl_pin, sda_pin)
# }

# ===================================================
# UMBRALES DE ALERTA
# ===================================================

THRESHOLDS = {
    # Vibración (RMS en m/s²)
    "MPU6050_rms": 10.0,

    # Temperatura ambiente (°C)
    "BME280_temperature": 50.0,

#     # Corriente eléctrica (A)
#     "ACS712_current": 25.0,
# 
#     # Peso (kg)
#     "HX711_weight": 15.0
}

# ===================================================
# AJUSTES AVANZADOS
# ===================================================

# Nivel de depuración (DEBUG, INFO, WARNING, ERROR)
LOG_LEVEL = "INFO"

# Habilitar modo bajo consumo (True/False)
LOW_POWER_MODE = False
