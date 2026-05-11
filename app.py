from flask import Flask, request, redirect, render_template, url_for, flash

import sqlite3

app = Flask(__name__)
app.secret_key = 'Unaclavesecreta'

#funcion para conectar a la base de datos
def get_db_connection():
    conn = sqlite3.connect("bd_instituto.db")
    conn.row_factory = sqlite3.Row
    return conn

@app.route("/")
def index():
    return redirect(url_for('estudiantes'))


@app.route("/estudiantes")
def estudiantes():
    conn = get_db_connection()
    estudiantes = conn.execute('SELECT * FROM estudiantes').fetchall()
    conn.close()
    return render_template('estudiantes.html', estudiantes = estudiantes)






# === RUTA: Mostrar formulario para NUEVO estudiante ===
@app.route("/estudiante/nuevo", methods=['GET'])
def nuevo_estudiante():
    return render_template('form_estudiante.html', estudiante=None)

# === RUTA: Mostrar formulario para EDITAR estudiante ===
@app.route("/estudiante/editar/<int:id>", methods=['GET'])
def editar_estudiante(id):
    conn = get_db_connection()
    estudiante = conn.execute("SELECT * FROM estudiantes WHERE id = ?", (id,)).fetchone()
    conn.close()
    if not estudiante:
        flash('Estudiante no encontrado', 'danger')
        return redirect(url_for('estudiantes'))
    return render_template('form_estudiante.html', estudiante=estudiante)

# === RUTA: GUARDAR o ACTUALIZAR (procesa el POST del formulario) ===
@app.route("/estudiante/guardar", methods=['POST'])
def guardar_estudiante():
    id = request.form.get('id')  # Si existe, es edición
    nombre = request.form['nombre']
    apellidos = request.form['apellidos']
    fecha_nacimiento = request.form['fecha_nacimiento']
    
    conn = get_db_connection()
    
    if id:  # === ACTUALIZAR ===
        conn.execute(
            "UPDATE estudiantes SET nombre = ?, apellidos = ?, fecha_nacimiento = ? WHERE id = ?",
            (nombre, apellidos, fecha_nacimiento, id)
        )
        flash('Estudiante actualizado correctamente', 'success')
    else:  # === CREAR NUEVO ===
        conn.execute(
            "INSERT INTO estudiantes (nombre, apellidos, fecha_nacimiento) VALUES (?, ?, ?)",
            (nombre, apellidos, fecha_nacimiento)
        )
        flash('Estudiante registrado correctamente', 'success')
    
    conn.commit()
    conn.close()
    return redirect(url_for('estudiantes'))

# === RUTA: ELIMINAR estudiante ===
@app.route("/estudiante/eliminar/<int:id>")
def eliminar_estudiante(id):
    conn = get_db_connection()
    # Primero eliminar inscripciones relacionadas (clave foránea)
    conn.execute("DELETE FROM inscripciones WHERE estudiante_id = ?", (id,))
    # Luego eliminar el estudiante
    conn.execute("DELETE FROM estudiantes WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    flash('Estudiante eliminado correctamente', 'success')
    return redirect(url_for('estudiantes'))








@app.route("/cursos")
def cursos():
    conn = get_db_connection()
    cursos = conn.execute('SELECT * FROM cursos').fetchall()
    conn.close()
    return render_template('cursos.html',cursos=cursos)

@app.route("/curso/nuevo", methods=['GET', 'POST'])
def nuevo_curso():
    if request.method == 'POST':
        #Leer contenido del formulario
        descripcion = request.form['descripcion']
        horas = request.form['horas']
        
        conn = get_db_connection()
        conn.execute('INSERT INTO cursos (descripcion, horas) VALUES (?, ?)', (descripcion, horas))
        
        conn.commit()
        conn.close()
        flash('Curso agregado corrrectamente', 'success')
        return redirect(url_for('cursos'))
        
    return render_template('form_curso.html')

@app.route('/curso/editar/<int:id>', methods=['GET', 'POST'])
def editar_curso(id):
    conn = get_db_connection()
    curso = conn.execute("SELECT * FROM cursos WHERE id = ?",(id,)).fetchone()
    if request.method == 'POST':
        descripcion = request.form['descripcion']
        horas = request.form['horas']
        
        conn.execute("UPDATE cursos SET descripcion = ?, horas = ? WHERE id = ?", (descripcion,horas,id))
        conn.commit()
        conn.close()
        flash('Curso actualizado', 'success')
        return redirect('form_curso.html', curso=curso)
    
    
    return render_template('form_curso.html', curso=curso)

@app.route('/curso/eliminar/<int:id>')
def eliminar_curso(id):
    conn = get_db_connection()
    conn.execute("DELETE FROM cursos WHERE id=?",(id,))
    conn.commit()
    conn.close()
    flash('Curso eliminado','success')
    return redirect(url_for('cursos'))

@app.route("/inscripciones")
def inscripciones():
    conn = get_db_connection()
    inscripciones = conn.execute(
        """
        SELECT i.id, 
            i.fecha, 
            e.nombre || ' ' || e.apellidos as estudiante, 
            c.descripcion as curso
        FROM inscripciones i
        JOIN estudiantes e ON i.estudiante_id = e.id
        JOIN cursos c ON i.curso_id = c.id
        """
        ).fetchall()
    conn.close()
    return render_template('inscripciones.html', inscripciones=inscripciones)

@app.route("/inscripcion/nueva",methods=['GET','POST'])
def nueva_inscripcion():
    conn = get_db_connection()
    #en caso de que sea POST, consolidar la inscripcion
    if request.method == 'POST':
        fecha = request.form['fecha']
        estudiante_id = request.form['estudiante_id']
        curso_id = request.form['curso_id']
        
        conn.execute(
            """
            INSERT INTO inscripciones
            (fecha, estudiante_id, curso_id)
            VALUE (?,?,?)
            """,(fecha,estudiante_id,curso_id)
        )
        conn.commit()
        conn.close()
        return redirect(url_for("inscripciones"))
    
    #en caso de GET enviar datos para mostrar el formulario
    estudiantes = conn.execute(
        """
        SELECT id, concat(nombre, ' ',apellidos) as nombre
        FROM estudiantes
        """
    ).fetchall()
    cursos = conn.execute(
        """
        SELECT id, descripcion FROM cursos
        """
    ).fetchall()
    conn.close()
    return render_template('form_inscripcion.html',estudiantes=estudiantes,cursos=cursos)

@app.route('/inscripcion/eliminar/<int:id>')
def eliminar_inscripcion(id):
    conn = get_db_connection()
    conn.execute("DELETE FROM inscripciones WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('inscripciones'))


if __name__ == "__main__":
    app.run(debug=True)