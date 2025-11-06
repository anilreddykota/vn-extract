-- Seed data for toll system
-- Insert sample gates
INSERT INTO gates (code, name, latitude, longitude, created_at) VALUES
('GATE_KA01', 'Bangalore Entry', 12.9716, 77.5946, NOW()),
('GATE_KA02', 'Mysore Exit', 12.2958, 76.6394, NOW()),
('GATE_MH01', 'Mumbai Entry', 19.0760, 72.8777, NOW()),
('GATE_MH02', 'Pune Exit', 18.5204, 73.8567, NOW()),
('GATE_DL01', 'Delhi Entry', 28.7041, 77.1025, NOW()),
('GATE_UP01', 'Noida Exit', 28.5355, 77.3910, NOW());

-- Insert distances between gates
INSERT INTO distances (gate_from_id, gate_to_id, distance_km, created_at) VALUES
(1, 2, 150.0, NOW()),  -- Bangalore to Mysore
(2, 1, 150.0, NOW()),  -- Mysore to Bangalore
(3, 4, 148.0, NOW()),  -- Mumbai to Pune
(4, 3, 148.0, NOW()),  -- Pune to Mumbai
(5, 6, 25.0, NOW()),   -- Delhi to Noida
(6, 5, 25.0, NOW());   -- Noida to Delhi

-- Insert toll rates
INSERT INTO toll_rates (name, vehicle_type, rate_per_km, flat_rate, created_at, updated_at) VALUES
('Motorbike Standard Rate', 'MOTORBIKE', 1.5, NULL, NOW(), NOW()),
('Car Standard Rate', 'CAR', 2.5, NULL, NOW(), NOW()),
('Truck Standard Rate', 'TRUCK', 5.0, NULL, NOW(), NOW()),
('Bus Standard Rate', 'BUS', 4.5, NULL, NOW(), NOW());

-- Insert some sample vehicles (optional)
INSERT INTO vehicles (plate_text, vehicle_type, first_seen_at, last_seen_at) VALUES
('KA01AB1234', 'CAR', NOW(), NOW()),
('MH02XY5678', 'CAR', NOW(), NOW()),
('DL12CD9012', 'TRUCK', NOW(), NOW());
