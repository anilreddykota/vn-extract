import sqlite3
from datetime import datetime

conn = sqlite3.connect('toll_system.db')
cursor = conn.cursor()

# Add some sample gates
gates_data = [
    ('GATE_KA01', 'Electronic City Toll Gate', 12.8449, 77.6690),
    ('GATE_KA02', 'Hosur Road Toll Gate', 12.9141, 77.6234),
    ('GATE_KA03', 'Bangalore Airport Toll Gate', 13.1986, 77.7066),
    ('GATE_KA04', 'Mysore Road Toll Gate', 12.9698, 77.5737)
]

for code, name, lat, lng in gates_data:
    cursor.execute("""
        INSERT INTO gates (code, name, latitude, longitude, created_at) 
        VALUES (?, ?, ?, ?, ?)
    """, (code, name, lat, lng, datetime.now()))

# Add some toll rates
rates_data = [
    ('Car Rate', 'CAR', 2.5),
    ('Truck Rate', 'TRUCK', 5.0),
    ('Motorbike Rate', 'MOTORBIKE', 1.5),
    ('Bus Rate', 'BUS', 4.0)
]

for name, vehicle_type, rate in rates_data:
    cursor.execute("""
        INSERT INTO toll_rates (name, vehicle_type, rate_per_km, created_at) 
        VALUES (?, ?, ?, ?)
    """, (name, vehicle_type, rate, datetime.now()))

conn.commit()

# Verify the data
cursor.execute("SELECT COUNT(*) FROM gates;")
gates_count = cursor.fetchone()[0]

cursor.execute("SELECT COUNT(*) FROM toll_rates;")
rates_count = cursor.fetchone()[0]

print(f"Added {gates_count} gates and {rates_count} toll rates")
print("Sample data seeded successfully!")

conn.close()