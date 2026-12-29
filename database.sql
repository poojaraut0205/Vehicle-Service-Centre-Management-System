-- Vehicle Service Centre : database, tables and sample data
-- Run once in MySQL Workbench. Running it again resets the data.

CREATE DATABASE IF NOT EXISTS service_centre_db;
USE service_centre_db;

DROP TABLE IF EXISTS service_jobs;
DROP TABLE IF EXISTS vehicles;
DROP TABLE IF EXISTS customers;

CREATE TABLE customers (
    customer_id INT PRIMARY KEY AUTO_INCREMENT,
    full_name   VARCHAR(100) NOT NULL,
    phone       VARCHAR(10)  NOT NULL UNIQUE,
    city        VARCHAR(60)  NOT NULL
);

CREATE TABLE vehicles (
    vehicle_id   INT PRIMARY KEY AUTO_INCREMENT,
    customer_id  INT NOT NULL,
    reg_number   VARCHAR(15) NOT NULL UNIQUE,
    model        VARCHAR(60) NOT NULL,
    vehicle_type VARCHAR(10) NOT NULL,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
    CHECK (vehicle_type IN ('BIKE', 'SCOOTER', 'CAR'))
);

CREATE TABLE service_jobs (
    job_id      INT PRIMARY KEY AUTO_INCREMENT,
    vehicle_id  INT NOT NULL,
    problem     VARCHAR(250) NOT NULL,
    booked_on   DATE NOT NULL,
    status      VARCHAR(12) NOT NULL DEFAULT 'BOOKED',
    labour_cost DECIMAL(10,2) NOT NULL DEFAULT 0,
    parts_cost  DECIMAL(10,2) NOT NULL DEFAULT 0,
    FOREIGN KEY (vehicle_id) REFERENCES vehicles(vehicle_id),
    CHECK (status IN ('BOOKED', 'IN_SERVICE', 'READY', 'DELIVERED')),
    CHECK (labour_cost >= 0 AND parts_cost >= 0)
);

INSERT INTO customers (full_name, phone, city) VALUES
('Arjun Mehta',  '9000000001', 'Pune'),
('Kavya Iyer',   '9000000002', 'Chennai'),
('Imran Shaikh', '9000000003', 'Mumbai'),
('Neha Gupta',   '9000000004', 'Jaipur');

INSERT INTO vehicles (customer_id, reg_number, model, vehicle_type) VALUES
(1, 'MH12AB1234', 'Honda Activa',   'SCOOTER'),
(1, 'MH12CD5678', 'Maruti Swift',   'CAR'),
(2, 'TN09EF4321', 'TVS Jupiter',    'SCOOTER'),
(3, 'MH01GH8765', 'Hero Splendor',  'BIKE'),
(4, 'RJ14JK2468', 'Hyundai i20',    'CAR');

INSERT INTO service_jobs
    (vehicle_id, problem, booked_on, status, labour_cost, parts_cost) VALUES
(1, 'General service and oil change', '2026-12-01', 'DELIVERED',  400, 650),
(2, 'Brake noise',                    '2026-12-10', 'DELIVERED',  900, 2200),
(3, 'Self start not working',         '2026-12-20', 'READY',      300, 1500),
(4, 'Chain loose',                    '2026-12-26', 'IN_SERVICE', 150, 0),
(5, 'AC not cooling',                 '2026-12-28', 'BOOKED',     0,   0);
