import network
import utime


class NetworkManager:
    def __init__(self, ssid, password, timeout=30, retry_delay=5):
        self.ssid = ssid
        self.password = password
        self.timeout = timeout
        self.retry_delay = retry_delay
        self.wifi = network.WLAN(network.STA_IF)

    def connect(self):
        """Conecta a WiFi con reconexión automática"""
        if self.wifi.isconnected():
            return True

        self.wifi.active(True)
        self.wifi.connect(self.ssid, self.password)

        start_time = utime.time()
        while utime.time() - start_time < self.timeout:
            if self.wifi.isconnected():
                print(f"Conectado a {self.ssid} | IP: {self.wifi.ifconfig()[0]}")
                return True
            utime.sleep_ms(500)

        print(f"Error: No se pudo conectar a {self.ssid}")
        return False

    def reconnect(self):
        """Reconexión forzada con backoff exponencial"""
        attempt = 1
        while not self.connect():
            delay = min(self.retry_delay * (2 ** attempt), 300)  # Backoff exponencial
            print(f"Reintento {attempt} en {delay}s...")
            utime.sleep(delay)
            attempt += 1
