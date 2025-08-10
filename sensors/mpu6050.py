from machine import I2C, Pin
import math
import time

class MPU6050:
    GRAVITY = 9.80665  # m/s²

    def __init__(self, scl_pin, sda_pin, address=0x68):
        # Constructor simplificado con parámetros posicionales
        self.i2c = I2C(scl=Pin(scl_pin), sda=Pin(sda_pin))
        self.address = address
        self._wake_sensor()
        self._calibrate()

    def _wake_sensor(self):
        self.i2c.writeto_mem(self.address, 0x6B, b'\x00')
        self.i2c.writeto_mem(self.address, 0x1C, b'\x18')
        time.sleep_ms(100)

    def _calibrate(self):
        samples = [self._read_raw() for _ in range(10)]  # Reducido para rapidez
        self.offset = {
            'x': sum(s[0] for s in samples) / len(samples),
            'y': sum(s[1] for s in samples) / len(samples),
            'z': sum(s[2] for s in samples) / len(samples) - 16384
        }

    def _read_raw(self):
        data = self.i2c.readfrom_mem(self.address, 0x3B, 6)
        x = (data[0] << 8) | data[1]
        y = (data[2] << 8) | data[3]
        z = (data[4] << 8) | data[5]
        return x, y, z

    def read(self):
        x, y, z = self._read_raw()
        accel_x = (x - self.offset['x']) / 2048.0 * self.GRAVITY
        accel_y = (y - self.offset['y']) / 2048.0 * self.GRAVITY
        accel_z = (z - self.offset['z']) / 2048.0 * self.GRAVITY
        return {
            'accel_x': round(accel_x, 3),
            'accel_y': round(accel_y, 3),
            'accel_z': round(accel_z, 3),
            'rms': round(math.sqrt(accel_x**2 + accel_y**2 + accel_z**2), 3)
        }
