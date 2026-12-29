-- Practice queries (run database.sql first)
USE service_centre_db;

-- 1. WHERE and ORDER BY
SELECT * FROM service_jobs WHERE status <> 'DELIVERED' ORDER BY booked_on;

-- 2. INNER JOIN across three tables
SELECT j.job_id, c.full_name, v.reg_number, j.problem, j.status
FROM service_jobs j
JOIN vehicles v  ON j.vehicle_id = v.vehicle_id
JOIN customers c ON v.customer_id = c.customer_id;

-- 3. LEFT JOIN with GROUP BY
SELECT c.full_name, COUNT(v.vehicle_id) AS vehicles
FROM customers c
LEFT JOIN vehicles v ON c.customer_id = v.customer_id
GROUP BY c.customer_id, c.full_name;

-- 4. SUM : revenue from delivered jobs, by vehicle type
SELECT v.vehicle_type, SUM(j.labour_cost + j.parts_cost) AS revenue
FROM service_jobs j
JOIN vehicles v ON j.vehicle_id = v.vehicle_id
WHERE j.status = 'DELIVERED'
GROUP BY v.vehicle_type;

-- 5. HAVING : customers with more than one vehicle
SELECT customer_id, COUNT(*) AS vehicles
FROM vehicles
GROUP BY customer_id
HAVING COUNT(*) > 1;

-- 6. Subquery : jobs costing more than the average
SELECT job_id, labour_cost + parts_cost AS total
FROM service_jobs
WHERE labour_cost + parts_cost >
      (SELECT AVG(labour_cost + parts_cost) FROM service_jobs);
