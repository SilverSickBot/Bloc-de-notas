from flask import Flask, render_template, request, redirect, url_for, session, jsonify
import mysql.connector
import os

# Configuramos Flask para que encuentre tus carpetas HTML y CSS
app = Flask(__name__, 
            template_folder='../HTML',  # Sube un nivel desde BACKEND y entra a HTML
            static_folder='../CSS')     # Sube un nivel desde BACKEND y entra a CSS

app.secret_key = 'notemint08'

# Conector de Railway
def get_db_connection():
    return mysql.connector.connect(
        host='monorail.proxy.rlwy.net',
        user='root',
        password='gSXeqMYcAthrrXFzzVrIpApMrdKRQDOL',
        database='railway',
        port=23423
    )

@app.route('/')
@app.route('/login', methods=['GET', 'POST'])
def login():
    msg = ''
    if request.method == 'POST' and 'usuario' in request.form and 'email' in request.form:
        usuario = request.form['usuario']
        email = request.form['email']
        
        try:
            conn = get_db_connection()
            cursor = conn.cursor(dictionary=True)
            cursor.execute('SELECT * FROM usuarios WHERE nombre = %s AND email = %s', (usuario, email))
            account = cursor.fetchone()
            cursor.close()
            conn.close()

            if account:
                session['loggedin'] = True
                session['id'] = account['id']
                session['nombre'] = account['nombre']
                return redirect(url_for('notas_page'))
            else:
                msg = "Usuario o email incorrecto."
        except Exception as e:
            msg = "Error de conexión con la base de datos."
            
    return render_template('index.html', msg=msg)

@app.route('/register', methods=['GET', 'POST'])
def register():
    msg = ''
    if request.method == 'POST' and 'usuario' in request.form and 'email' in request.form:
        usuario = request.form['usuario']
        email = request.form['email']
        
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute('INSERT INTO usuarios(nombre, email) VALUES(%s, %s)', (usuario, email))
            conn.commit()
            cursor.close()
            conn.close()
            msg = '¡Cuenta registrada!'
        except Exception as e:
            msg = 'Error al registrar.'
            
    return render_template('registro.html', msg=msg)

@app.route('/notas')
def notas_page():
    if 'loggedin' not in session:
        return redirect(url_for('login'))
    # Nota: Asegúrate que el archivo se llame NoteMint.html dentro de la carpeta HTML
    return render_template('NoteMint.html', usuario=session['nombre'])

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

# Vital para Vercel
app = app

if __name__ == "__main__":
    app.run(debug=True)