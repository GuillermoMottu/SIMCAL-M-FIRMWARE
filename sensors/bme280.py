from machine import I2C, Pin
import time

class BME280:
    def __init__(self, scl_pin, sda_pin, address=0x76):
        # Constructor simplificado con parámetros posicionales
        self.i2c = I2C(scl=Pin(scl_pin), sda=Pin(sda_pin))
        self.address = address
        self._load_calibration()
        self.i2c.writeto_mem(self.address, 0xF4, b'\x27')
        time.sleep_ms(100)

    def _load_calibration(self):
        calib = self.i2c.readfrom_mem(self.address, 0x88, 24)
        self.dig_T = [
            (calib[1] << 8) | calib[0],
            (calib[3] << 8) | calib[2],
            (calib[5] << 8) | calib[4]
        ]

    def _compensate_temperature(self, raw_temp):
        var1 = (raw_temp / 16384.0 - self.dig_T[0] / 1024.0) * self.dig_T[1]
        var2 = ((raw_temp / 131072.0 - self.dig_T[0] / 8192.0) ** 2) * self.dig_T[2]
        return (var1 + var2) / 5120.0

    def read(self):
        data = self.i2c.readfrom_mem(self.address, 0xF7, 8)
        raw_temp = (data[3] << 12) | (data[4] << 4) | (data[5] >> 4)
        raw_hum = (data[6] << 8) | data[7]
        temp = self._compensate_temperature(raw_temp)
        hum = raw_hum / 1024.0
        return {
            'temperature': round(temp, 1),
            'humidity': round(min(max(hum, 0), 100), 1)
        }
