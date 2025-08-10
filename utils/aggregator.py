import math
import utime


class Aggregator:
    def __init__(self, buffer_size=60, aggregation_interval=60):
        """
        buffer_size: Máximo de lecturas por sensor (ej: 60 = 1 min a 1Hz)
        aggregation_interval: Segundos entre cálculos (60 = cada minuto)
        """
        self.buffer = {}
        self.buffer_size = buffer_size
        self.aggregation_interval = aggregation_interval
        self.last_aggregation = utime.time()

    def add_reading(self, sensor_type, values):
        """Añade lectura al buffer y devuelve agregados si es tiempo"""
        # Inicializar buffer para nuevo sensor
        if sensor_type not in self.buffer:
            self.buffer[sensor_type] = {metric: [] for metric in values.keys()}

        # Añadir valores al buffer
        for metric, value in values.items():
            if metric in self.buffer[sensor_type]:
                self.buffer[sensor_type][metric].append(value)

                # Limitar tamaño del buffer
                if len(self.buffer[sensor_type][metric]) > self.buffer_size:
                    self.buffer[sensor_type][metric].pop(0)

        # Verificar si es tiempo de calcular
        current_time = utime.time()
        if current_time - self.last_aggregation >= self.aggregation_interval:
            return self.compute_aggregates()
        return None

    def compute_aggregates(self):
        """Calcula estadísticas para todos los sensores"""
        aggregates = {}

        for sensor_type, metrics in self.buffer.items():
            for metric, values in metrics.items():
                if not values:
                    continue

                key_prefix = f"{sensor_type}_{metric}"

                # Cálculo de estadísticas básicas
                min_val = min(values)
                max_val = max(values)
                mean_val = sum(values) / len(values)

                # Desviación estándar (solo si hay suficientes datos)
                std_val = 0.0
                if len(values) > 1:
                    variance = sum((x - mean_val) ** 2 for x in values) / (len(values) - 1)
                    std_val = math.sqrt(variance)

                # Guardar resultados
                aggregates[f"{key_prefix}_min"] = min_val
                aggregates[f"{key_prefix}_max"] = max_val
                aggregates[f"{key_prefix}_mean"] = mean_val
                aggregates[f"{key_prefix}_std"] = std_val

        # Reiniciar temporizador y buffer
        self.last_aggregation = utime.time()
        self.buffer = {}
        return aggregates
