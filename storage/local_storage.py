import ujson
import uos


class LocalStorage:
    def __init__(self, filename="data.json", max_size=10000):
        self.filename = filename
        self.max_size = max_size  # Máximo registros antes de rotación
        self._init_file()

    def _init_file(self):
        if self.filename not in uos.listdir():
            with open(self.filename, "w") as f:
                ujson.dump([], f)

    def _rotate_file(self):
        """Rotar archivo cuando alcanza tamaño máximo"""
        with open(self.filename, "r") as f:
            data = ujson.load(f)

        if len(data) >= self.max_size:
            backup_name = f"{utime.time()}_backup.json"
            uos.rename(self.filename, backup_name)
            with open(self.filename, "w") as f:
                ujson.dump([], f)

    def save(self, record):
        self._rotate_file()

        with open(self.filename, "r") as f:
            data = ujson.load(f)

        data.append(record)

        with open(self.filename, "w") as f:
            ujson.dump(data, f)

    def flush_to_server(self, callback):
        """Envía datos al servidor y vacía el archivo"""
        with open(self.filename, "r") as f:
            data = ujson.load(f)

        if data and callback(data):
            with open(self.filename, "w") as f:
                ujson.dump([], f)
