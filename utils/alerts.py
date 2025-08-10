class AlertSystem:
    def __init__(self, thresholds, hysteresis=0.1):
        """
        thresholds: Diccionario de umbrales (ej: {'MPU6050_rms': 10.0})
        hysteresis: Margen para evitar oscilaciones (10% del umbral)
        """
        self.thresholds = thresholds
        self.hysteresis = hysteresis
        self.alert_states = {}  # Guarda estado actual de cada alerta

    def check(self, sensor_type, values):
        """Verifica todos los umbrales para una lectura de sensor"""
        active_alerts = []

        for metric, value in values.items():
            alert_key = f"{sensor_type}_{metric}"

            # Saltar si no hay umbral definido
            if alert_key not in self.thresholds:
                continue

            threshold = self.thresholds[alert_key]
            hysteresis_margin = threshold * self.hysteresis

            # Determinar estado actual
            is_above = value > threshold
            was_above = self.alert_states.get(alert_key, False)

            # Detectar transiciones
            if is_above and not was_above:
                active_alerts.append(f"{alert_key.upper()}: {value} > {threshold}")
                self.alert_states[alert_key] = True

            elif not is_above and was_above and value < (threshold - hysteresis_margin):
                self.alert_states[alert_key] = False

        return active_alerts if active_alerts else None
