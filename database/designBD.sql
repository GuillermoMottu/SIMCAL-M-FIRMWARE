-- Esquema recomendado
CREATE TABLE mpu6050_data (
    timestamp TIMESTAMPTZ PRIMARY KEY,
    accel_x REAL, accel_y REAL, accel_z REAL, rms REAL
);

CREATE TABLE bme280_data (
    timestamp TIMESTAMPTZ PRIMARY KEY,
    temperature REAL, humidity REAL
);

CREATE TABLE acs712_data (
    timestamp TIMESTAMPTZ PRIMARY KEY,
    current REAL
);

CREATE TABLE hx711_data (
    timestamp TIMESTAMPTZ PRIMARY KEY,
    weight REAL
);

CREATE TABLE alerts (
    timestamp TIMESTAMPTZ,
    sensor_type VARCHAR(20),
    message TEXT
);