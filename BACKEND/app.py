from flask import Flask, render_template, request, redirect, url_for, session, jsonify
import mysql.connector # ESTO DEBE COINCIDIR CON REQUIREMENTS.TXT
import os

# Configuración de rutas para carpetas en la raíz
base_dir = os.path.abspath(os.path.dirname(__file__))
template_dir = os.path.join(base_dir, '..', 'HTML')
static_dir = os.path.join(base_dir, '..', 'CSS')

app = Flask(__name__, template_folder="HTML")
            template_folder=template_dir, 
            static_folder=static_dir)

app.secret_key = 'notemint08'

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
    if request.method == 'POST':
        usuario = request.form.get('usuario')
        email = request.form.get('email')
        try:
            conn = get_db_connection()
            cursor = conn.cursor(dictionary=True)
            cursor.execute('SELECT * FROM usuarios WHERE nombre = %s AND email = %s', (usuario, email))
            account = cursor.fetchone()
            cursor.close()
            conn.close()
            if account:
                session['loggedin'] = True
                session['nombre'] = account['nombre']
                return redirect(url_for('notas_page'))
            else:
                msg = "Datos incorrectos."
        except:
            msg = "Error de base de datos."
    return render_template('index.html', msg=msg)

@app.route('/notas')
def notas_page():
    if 'loggedin' not in session:
        return redirect(url_for('login'))
    return render_template('NoteMint.html', usuario=session['nombre'])

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

app = app # Requerido por Vercel