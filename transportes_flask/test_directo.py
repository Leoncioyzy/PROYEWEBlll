from db import get_connection

print("=== TEST DE ELIMINACIÓN DIRECTA ===\n")

conn = get_connection()
cur = conn.cursor()

# Mostrar vehículos actuales
print("1. Vehículos ANTES:")
cur.execute("SELECT * FROM vehiculos")
vehiculos = cur.fetchall()
for v in vehiculos:
    print(f"   ID: {v[0]}, Matrícula: {v[1]}")

# Crear un vehículo de prueba
print("\n2. Creando vehículo de prueba...")
cur.execute("INSERT INTO vehiculos (matricula, tipo_id, capacidad) VALUES ('TEST-999', 1, 100)")
conn.commit()
print("   ✅ Vehículo creado")

# Mostrar de nuevo
print("\n3. Vehículos DESPUÉS de crear:")
cur.execute("SELECT * FROM vehiculos")
vehiculos = cur.fetchall()
for v in vehiculos:
    print(f"   ID: {v[0]}, Matrícula: {v[1]}")

# Obtener el ID del vehículo de prueba
cur.execute("SELECT id FROM vehiculos WHERE matricula='TEST-999'")
test_id = cur.fetchone()[0]
print(f"\n4. ID del vehículo de prueba: {test_id}")

# Eliminar el vehículo de prueba
print("\n5. Eliminando vehículo de prueba...")
cur.execute("DELETE FROM vehiculos WHERE id=%s", (test_id,))
conn.commit()
print("   ✅ Vehículo eliminado")

# Mostrar final
print("\n6. Vehículos DESPUÉS de eliminar:")
cur.execute("SELECT * FROM vehiculos")
vehiculos = cur.fetchall()
for v in vehiculos:
    print(f"   ID: {v[0]}, Matrícula: {v[1]}")

cur.close()
conn.close()

print("\n=== FIN DEL TEST ===")