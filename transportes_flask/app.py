from flask import Flask, render_template, request, redirect, url_for, flash
from db import get_connection

app = Flask(__name__)
app.secret_key = 'sistema_transportes_secret_key_2024'

# ======================
# HOME
# ======================
@app.route('/')
def index():
    return render_template('index.html')


# ======================================================
# ===================== VEHÍCULOS ======================
# ======================================================
@app.route('/vehiculos')
def vehiculos():
    conn = None
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT v.id, v.matricula, t.nombre as tipo_nombre, v.capacidad
            FROM vehiculos v
            JOIN tiposvehiculo t ON v.tipo_id = t.id
            ORDER BY v.id
        """)
        data = cur.fetchall()
        cur.close()
        return render_template('vehiculos.html', vehiculos=data)
    except Exception as e:
        flash(f'Error: {str(e)}', 'danger')
        return render_template('vehiculos.html', vehiculos=[])
    finally:
        if conn:
            conn.close()


@app.route('/vehiculos/nuevo')
def vehiculos_nuevo():
    conn = None
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT id, nombre FROM tiposvehiculo ORDER BY nombre")
        tipos = cur.fetchall()
        cur.close()
        return render_template('vehiculos_form.html', tipos=tipos, vehiculo=None)
    except Exception as e:
        flash(f'Error: {str(e)}', 'danger')
        return redirect(url_for('vehiculos'))
    finally:
        if conn:
            conn.close()


@app.route('/vehiculos/guardar', methods=['POST'])
def vehiculos_guardar():
    conn = None
    try:
        matricula = request.form['matricula'].strip()
        tipo_id = request.form['tipo_id']
        capacidad = request.form['capacidad']
        
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO vehiculos (matricula, tipo_id, capacidad)
            VALUES (%s, %s, %s)
        """, (matricula, tipo_id, capacidad))
        conn.commit()
        cur.close()
        flash('Vehículo guardado exitosamente', 'success')
    except Exception as e:
        if conn:
            conn.rollback()
        flash(f'Error al guardar: {str(e)}', 'danger')
    finally:
        if conn:
            conn.close()
    return redirect(url_for('vehiculos'))


@app.route('/vehiculos/editar/<int:id>')
def vehiculos_editar(id):
    conn = None
    try:
        conn = get_connection()
        cur = conn.cursor()
        
        cur.execute("SELECT * FROM vehiculos WHERE id=%s", (id,))
        vehiculo = cur.fetchone()
        
        cur.execute("SELECT id, nombre FROM tiposvehiculo ORDER BY nombre")
        tipos = cur.fetchall()
        cur.close()
        
        return render_template('vehiculos_form.html', tipos=tipos, vehiculo=vehiculo)
    except Exception as e:
        flash(f'Error: {str(e)}', 'danger')
        return redirect(url_for('vehiculos'))
    finally:
        if conn:
            conn.close()


@app.route('/vehiculos/actualizar/<int:id>', methods=['POST'])
def vehiculos_actualizar(id):
    conn = None
    try:
        matricula = request.form['matricula'].strip()
        tipo_id = request.form['tipo_id']
        capacidad = request.form['capacidad']
        
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            UPDATE vehiculos 
            SET matricula=%s, tipo_id=%s, capacidad=%s
            WHERE id=%s
        """, (matricula, tipo_id, capacidad, id))
        conn.commit()
        cur.close()
        flash('Vehículo actualizado exitosamente', 'success')
    except Exception as e:
        if conn:
            conn.rollback()
        flash(f'Error: {str(e)}', 'danger')
    finally:
        if conn:
            conn.close()
    return redirect(url_for('vehiculos'))


@app.route('/vehiculos/eliminar/<int:id>')
def vehiculos_eliminar(id):
    conn = None
    cur = None
    try:
        conn = get_connection()
        cur = conn.cursor()
        
        # Verificar viajes asociados ANTES de intentar eliminar
        cur.execute("SELECT COUNT(*) FROM viajes WHERE vehiculo_id=%s", (id,))
        count = cur.fetchone()[0]
        
        if count > 0:
            flash(f' No se puede eliminar: el vehículo tiene {count} viaje(s) asociado(s)', 'danger')
        else:
            # Solo intenta eliminar si NO hay viajes
            cur.execute("DELETE FROM vehiculos WHERE id=%s", (id,))
            
            if cur.rowcount > 0:
                conn.commit()
                flash('Vehículo eliminado exitosamente', 'success')
            else:
                flash(' No se encontró el vehículo', 'warning')
        
    except Exception as e:
        if conn:
            conn.rollback()
        # Capturar específicamente errores de clave foránea
        error_msg = str(e)
        if 'foreign key constraint' in error_msg.lower():
            flash(' No se puede eliminar: el vehículo tiene registros relacionados', 'danger')
        else:
            flash(f' Error al eliminar: {error_msg}', 'danger')
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()
    
    return redirect(url_for('vehiculos'))
# ======================================================
# ================== TIPOS VEHÍCULO ====================
# ======================================================
@app.route('/tipos_vehiculo')
def tipos_vehiculo():
    conn = None
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT * FROM tiposvehiculo ORDER BY nombre")
        data = cur.fetchall()
        cur.close()
        return render_template('tipos_vehiculo.html', tipos=data)
    except Exception as e:
        flash(f'Error: {str(e)}', 'danger')
        return render_template('tipos_vehiculo.html', tipos=[])
    finally:
        if conn:
            conn.close()


@app.route('/tipos_vehiculo/nuevo')
def tipos_nuevo():
    return render_template('tipos_vehiculo_form.html', tipo=None)


@app.route('/tipos_vehiculo/guardar', methods=['POST'])
def tipos_guardar():
    conn = None
    try:
        nombre = request.form['nombre'].strip()
        
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("INSERT INTO tiposvehiculo (nombre) VALUES (%s)", (nombre,))
        conn.commit()
        cur.close()
        flash('Tipo guardado exitosamente', 'success')
    except Exception as e:
        if conn:
            conn.rollback()
        flash(f'Error: {str(e)}', 'danger')
    finally:
        if conn:
            conn.close()
    return redirect(url_for('tipos_vehiculo'))


@app.route('/tipos_vehiculo/editar/<int:id>')
def tipos_editar(id):
    conn = None
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT * FROM tiposvehiculo WHERE id=%s", (id,))
        tipo = cur.fetchone()
        cur.close()
        return render_template('tipos_vehiculo_form.html', tipo=tipo)
    except Exception as e:
        flash(f'Error: {str(e)}', 'danger')
        return redirect(url_for('tipos_vehiculo'))
    finally:
        if conn:
            conn.close()


@app.route('/tipos_vehiculo/actualizar/<int:id>', methods=['POST'])
def tipos_actualizar(id):
    conn = None
    try:
        nombre = request.form['nombre'].strip()
        
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("UPDATE tiposvehiculo SET nombre=%s WHERE id=%s", (nombre, id))
        conn.commit()
        cur.close()
        flash('Tipo actualizado exitosamente', 'success')
    except Exception as e:
        if conn:
            conn.rollback()
        flash(f'Error: {str(e)}', 'danger')
    finally:
        if conn:
            conn.close()
    return redirect(url_for('tipos_vehiculo'))


@app.route('/tipos_vehiculo/eliminar/<int:id>')
def tipos_eliminar(id):
    conn = None
    cur = None
    try:
        conn = get_connection()
        cur = conn.cursor()
        
        # Verificar vehículos asociados ANTES de intentar eliminar
        cur.execute("SELECT COUNT(*) FROM vehiculos WHERE tipo_id=%s", (id,))
        count = cur.fetchone()[0]
        
        if count > 0:
            flash(f' No se puede eliminar: hay {count} vehículo(s) con este tipo', 'danger')
        else:
            cur.execute("DELETE FROM tiposvehiculo WHERE id=%s", (id,))
            
            if cur.rowcount > 0:
                conn.commit()
                flash(' Tipo eliminado exitosamente', 'success')
            else:
                flash(' No se encontró el tipo', 'warning')
        
    except Exception as e:
        if conn:
            conn.rollback()
        error_msg = str(e)
        if 'foreign key constraint' in error_msg.lower():
            flash(' No se puede eliminar: el tipo tiene vehículos asociados', 'danger')
        else:
            flash(f' Error al eliminar: {error_msg}', 'danger')
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()
    
    return redirect(url_for('tipos_vehiculo'))

# ======================================================
# ================= ESTADOS DE VIAJE ===================
# ======================================================
@app.route('/estados_viaje')
def estados_viaje():
    conn = get_connection()
    cur = conn.cursor()

    # Estados (id, nombre)
    cur.execute("SELECT id, nombre FROM estadosviaje ORDER BY nombre")
    estados = cur.fetchall()

    estados_con_viajes = []

    for estado in estados:
        estado_id = estado[0]
        estado_nombre = estado[1]

        cur.execute("""
            SELECT id, origen, destino
            FROM viajes
            WHERE estado_id = %s
            ORDER BY id
        """, (estado_id,))

        viajes = cur.fetchall()

        estados_con_viajes.append({
            'id': estado_id,
            'nombre': estado_nombre,
            'viajes': viajes
        })

    cur.close()
    conn.close()

    return render_template(
        'estados_viaje.html',
        estados=estados_con_viajes
    )

# ======================================================
# ======================= VIAJES =======================
# ======================================================
# =========================
# VIAJES (FORMULARIO)
# =========================
@app.route('/viajes')
def viajes():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT id, matricula FROM vehiculos ORDER BY matricula")
    vehiculos = cur.fetchall()

    cur.execute("SELECT id, nombre FROM estadosviaje ORDER BY nombre")
    estados = cur.fetchall()

    cur.close()
    conn.close()

    return render_template(
        'viajes_form.html',
        vehiculos=vehiculos,
        estados=estados,
        viaje=None
    )


# =========================
# GUARDAR VIAJE
# =========================
@app.route('/viajes/guardar', methods=['POST'])
def viajes_guardar():
    vehiculo_id = request.form['vehiculo_id']
    origen = request.form['origen']
    destino = request.form['destino']
    fecha = request.form['fecha']
    estado_id = request.form['estado_id']

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO viajes (vehiculo_id, origen, destino, fecha, estado_id)
        VALUES (%s, %s, %s, %s, %s)
    """, (vehiculo_id, origen, destino, fecha, estado_id))

    conn.commit()
    cur.close()
    conn.close()

    flash('Viaje registrado correctamente', 'success')
    return redirect(url_for('viajes_lista'))


# =========================
# LISTA DE VIAJES
# =========================
@app.route('/viajes/lista')
def viajes_lista():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT v.id, ve.matricula, v.origen, v.destino,
               DATE_FORMAT(v.fecha, '%Y-%m-%d %H:%i'),
               e.nombre
        FROM viajes v
        JOIN vehiculos ve ON v.vehiculo_id = ve.id
        JOIN estadosviaje e ON v.estado_id = e.id
        ORDER BY v.id DESC
    """)

    viajes = cur.fetchall()
    cur.close()
    conn.close()

    return render_template('viajes.html', viajes=viajes)
if __name__ == '__main__':
    app.run(debug=True)
