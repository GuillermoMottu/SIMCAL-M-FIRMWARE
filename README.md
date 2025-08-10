# SIMCAL-M-FIRMWARE - Sistema de Monitoreo para Máquinas CNC


---

## 📄 Descripción del Proyecto
**SIMCAL-M-FIRMWARE** es un sistema integral de monitoreo para máquinas CNC que emplea sensores conectados a un **ESP32** para recolectar datos en tiempo real sobre vibraciones, temperatura, humedad y otros parámetros críticos.  
El firmware procesa estos datos, detecta anomalías y envía información (procesada y cruda) a servidores backend para análisis y visualización.

---

## 🚀 Características Clave
- 🚨 **Detección de anomalías en tiempo real** con alertas configurables.  
- 📊 **Agregación de datos** con estadísticas: mínimo, máximo, media y desviación estándar.  
- 💾 **Almacenamiento local resistente** con rotación automática de archivos.  
- 📡 **Comunicación dual**:  
  - MQTT para alertas y datos agregados.  
  - HTTP para datos crudos.  
- 🔋 **Gestión de energía eficiente** con modo de bajo consumo.  
- ⏱ **Sincronización horaria precisa** vía NTP.  
- 🔁 **Reconexión automática** en caso de fallos de red.  

---

## 🖥️ Diagrama de Arquitectura

```mermaid
graph TD
    A[Sensores] --> B(ESP32)
    B --> C{Procesamiento}
    C --> D[Almacenamiento Local]
    C --> E[Detección de Alertas]
    C --> F[Agregación de Datos]
    D --> G[Envío por Lotes]
    E --> H[Envío Inmediato]
    F --> I[Envío Periódico]
    G --> J[Servidor Backend]
    H --> J
    I --> J
    J --> K[Base de Datos]
    J --> L[Frontend Dashboard]
```

---

## 📂 Estructura de Archivos
```
SIMCAL-M-FIRMWARE/
├── database/
│   ├── designBD.sql              # Esquema de la base de datos
│   └── scripts/                  # Scripts adicionales para DB
├── sensors/
│   ├── bme280.py                  # Driver para sensor BME280
│   └── mpu6050.py                 # Driver para sensor MPU6050
├── storage/
│   ├── local_storage.py           # Almacenamiento local en JSON
│   └── postgress.py               # Conexión a PostgreSQL
├── utils/
│   ├── aggregators.py             # Lógica de agregación de datos
│   ├── alerts.py                  # Sistema de alertas
│   ├── network_utils.py           # Gestión de WiFi
│   ├── time_utils.py              # Sincronización horaria
│   └── http_client.py             # Cliente HTTP
├── config.py                      # Configuración
├── main.py                        # Programa principal
└── requirements.txt               # Dependencias
```

---

## 📡 Sensores Soportados
| Sensor  | Parámetros Medidos | Precisión                | Frecuencia |
|---------|-------------------|--------------------------|------------|
| MPU6050 | Aceleración (X,Y,Z), RMS | ±0.001 m/s² | 1–1000 Hz |
| BME280  | Temperatura, Humedad    | ±0.1°C, ±1% RH | 1–10 Hz |
| ACS712  | Corriente Eléctrica     | ±0.05 A       | 1–100 Hz |
| HX711   | Peso                    | ±0.01 g       | 1–80 Hz |

---

## ⚙️ Configuración (`config.py`)
```python
DEVICE_NAME = "CNC-Monitor-01"
AGGREGATION_INTERVAL = 60  # Segundos

WIFI_SSID = "tu_red_wifi"
WIFI_PASSWORD = "tu_password"
MQTT_SERVER = "192.168.1.50"
MQTT_PORT = 1883
MQTT_USER = "usuario_mqtt"
MQTT_PASSWORD = "password_mqtt"

ENABLE_RAW_UPLOAD = True
RAW_UPLOAD_INTERVAL = 30
RAW_ENDPOINT_URL = "http://tu-frontend.com/api/raw-data"
RAW_ENDPOINT_TOKEN = "token_autenticacion"

THRESHOLDS = {
    "MPU6050_rms": 10.0,
    "BME280_temperature": 50.0,
    "ACS712_current": 25.0,
    "HX711_weight": 15.0
}

LOG_LEVEL = "INFO"
LOW_POWER_MODE = False
```

---

## 🔄 Flujo de Operación

```mermaid
sequenceDiagram
    participant Sensores
    participant ESP32
    participant Almacenamiento
    participant Servidores
    
    loop Cada Segundo
        ESP32->>Sensores: Leer datos
        Sensores->>ESP32: Datos crudos
        ESP32->>ESP32: Detectar alertas
        alt Hay alertas
            ESP32->>Almacenamiento: Guardar alerta
            ESP32->>Servidores: Enviar alerta (MQTT)
        end
        ESP32->>ESP32: Agregar datos a buffer
        alt Intervalo de agregación alcanzado
            ESP32->>ESP32: Calcular estadísticas
            ESP32->>Almacenamiento: Guardar agregados
            ESP32->>Servidores: Enviar agregados (MQTT)
        end
        ESP32->>Almacenamiento: Guardar datos crudos
        alt Intervalo de envío crudo alcanzado
            ESP32->>Servidores: Enviar datos crudos (HTTP)
        end
    end
```

---

## 🛠 Instalación y Uso

**Requisitos previos**
- ESP32 con MicroPython.
- Sensores compatibles.

**Pasos:**
```bash
git clone https://github.com/tu-usuario/SIMCAL-M-FIRMWARE.git

mpremote mip install micropython-umqtt.simple
mpremote mip install micropython-urequests
mpremote mip install micropython-ntptime

mpremote fs cp sensors/ :
mpremote fs cp storage/ :
mpremote fs cp utils/ :
mpremote fs cp config.py :
mpremote fs cp main.py :

mpremote run main.py
```

---

## 📦 Formatos de Datos

**Datos Crudos (HTTP)**
```json
{
  "type": "raw",
  "timestamp": "2023-10-15T14:30:45Z",
  "sensors": {
    "MPU6050": {
      "accel_x": 0.12,
      "accel_y": -0.05,
      "accel_z": 9.78,
      "rms": 9.81
    },
    "BME280": {
      "temperature": 25.3,
      "humidity": 45.2
    }
  }
}
```

**Alertas (MQTT)**
```json
{
  "type": "alert",
  "sensor": "MPU6050",
  "timestamp": "2023-10-15T14:31:10Z",
  "message": "MPU6050_RMS: 12.5 > 10.0",
  "values": {
    "accel_x": 1.25,
    "accel_y": 0.87,
    "accel_z": 12.35,
    "rms": 12.5
  }
}
```

**Datos Agregados (MQTT)**
```json
{
  "type": "aggregate",
  "sensor": "BME280",
  "timestamp": "2023-10-15T14:35:00Z",
  "data": {
    "BME280_temperature_min": 24.8,
    "BME280_temperature_max": 26.2,
    "BME280_temperature_mean": 25.5,
    "BME280_temperature_std": 0.35,
    "BME280_humidity_min": 42.1,
    "BME280_humidity_max": 46.7,
    "BME280_humidity_mean": 44.3,
    "BME280_humidity_std": 1.2
  }
}
```

---

## 🤝 Contribución
1. Haz un fork del repositorio.  
2. Crea una rama (`feature/NuevaFuncionalidad`).  
3. Commit de tus cambios.  
4. Push y abre un Pull Request.  

---

## 📜 Licencia
Distribuido bajo la licencia MIT. Consulta el archivo LICENSE.

---

## 📧 Contacto
Proyecto desarrollado por **Guillermo Mottú** - mottu.guillermo@gmail.com
