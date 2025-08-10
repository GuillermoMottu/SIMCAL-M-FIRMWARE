import psycopg2
import psycopg2.pool
from datetime import datetime


class PostgreSQL:
    def __init__(self, max_connections=5, **kwargs):
        self.pool = psycopg2.pool.SimpleConnectionPool(
            1, max_connections, **kwargs
        )
        self._create_tables()

    def _create_tables(self):
        conn = self.pool.getconn()
        try:
            with conn.cursor() as cur:
                # Tabla para cada tipo de sensor
                cur.execute("""
                    CREATE TABLE IF NOT EXISTS vibration (
                        timestamp TIMESTAMPTZ PRIMARY KEY,
                        accel_x REAL, accel_y REAL, accel_z REAL,
                        rms REAL
                    );

                    CREATE TABLE IF NOT EXISTS environment (
                        timestamp TIMESTAMPTZ PRIMARY KEY,
                        temperature REAL,
                        humidity REAL
                    );

                    CREATE TABLE IF NOT EXISTS electrical (
                        timestamp TIMESTAMPTZ PRIMARY KEY,
                        current REAL,
                        voltage REAL
                    );

                    CREATE TABLE IF NOT EXISTS weight (
                        timestamp TIMESTAMPTZ PRIMARY KEY,
                        weight REAL
                    );

                    CREATE TABLE IF NOT EXISTS alerts (
                        timestamp TIMESTAMPTZ,
                        sensor_type VARCHAR(20),
                        message TEXT
                    );
                """)
                conn.commit()
        finally:
            self.pool.putconn(conn)

    def save_sensor_data(self, sensor_type, data):
        conn = self.pool.getconn()
        try:
            with conn.cursor() as cur:
                table_map = {
                    "MPU6050": "vibration",
                    "BME280": "environment",
                    "ACS712": "electrical",
                    "HX711": "weight"
                }

                if sensor_type not in table_map:
                    raise ValueError(f"Tipo de sensor inválido: {sensor_type}")

                table = table_map[sensor_type]
                columns = list(data.keys())
                values = list(data.values())

                query = f"""
                    INSERT INTO {table} (timestamp, {", ".join(columns)})
                    VALUES (%s, {", ".join(["%s"] * len(values))})
                    ON CONFLICT (timestamp) DO NOTHING
                """
                cur.execute(query, [datetime.utcnow()] + values)
                conn.commit()
        finally:
            self.pool.putconn(conn)
