import ntptime
import utime


class TimeSync:
    def __init__(self, ntp_server="mx.pool.ntp.org", tz_offset=-3):
        self.ntp_server = ntp_server
        self.tz_offset = tz_offset * 3600  # Offset horario en segundos

    def sync(self):
        """Sincroniza tiempo con servidor NTP"""
        try:
            ntptime.host = self.ntp_server
            ntptime.settime()
            print("Tiempo sincronizado con NTP")
            return True
        except Exception as e:
            print(f"Error NTP: {e}")
            return False

    def get_localtime(self):
        """Devuelve tiempo local con offset"""
        return utime.localtime(utime.time() + self.tz_offset)

    def get_iso_timestamp(self):
        """Devuelve timestamp en formato ISO 8601"""
        year, month, day, hour, minute, second, _, _ = self.get_localtime()
        return f"{year}-{month:02d}-{day:02d}T{hour:02d}:{minute:02d}:{second:02d}Z"
