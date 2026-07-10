from flask import Flask, render_template, request, redirect, url_for, session, jsonify
<<<<<<< HEAD
import mysql.connector
from mysql.connector import Error
import os
from dotenv import load_dotenv
from pathlib import Path

env_path = Path(__file__).parent / ".env"
load_dotenv(env_path)

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "clave_secreta_segura_123")
=======
import mysql.connector # ESTO DEBE COINCIDIR CON REQUIREMENTS.TXT
import os

# Configuración de rutas para carpetas en la raíz
base_dir = os.path.abspath(os.path.dirname(__file__))
template_dir = os.path.join(base_dir, '..', 'HTML')
static_dir = os.path.join(base_dir, '..', 'CSS')

app = Flask(__name__, template_folder="HTML")
            template_folder=template_dir, 
            static_folder=static_dir)
>>>>>>> d2022117852edcd64304cd17ecff6499ea108f72

def get_connection():
    try:
        conn = mysql.connector.connect(
            host     = os.getenv("MYSQLHOST",     "monorail.proxy.rlwy.net"),
            port     = int(os.getenv("MYSQLPORT", 23423)),
            user     = os.getenv("MYSQLUSER",     "root"),
            password = os.getenv("MYSQLPASSWORD", "gSXeqMYcAthrrXFzzVrIpApMrdKRQDOL"),
            database = os.getenv("MYSQLDATABASE", "railway"),
        )
        return conn
    except Error as e:
        print(f"[DB ERROR] {e}")
        return None

<<<<<<< HEAD
def logueado():
    return "usuario_id" in session

# ══════════════════════════════════════════════════════════════════════════════
#   RUTAS DE AUTENTICACIÓN
# ══════════════════════════════════════════════════════════════════════════════

@app.route("/", methods=["GET", "POST"])
@app.route("/login", methods=["GET", "POST"])
def login():
    msg = ""
    if request.method == "POST":
        entrada = request.form.get("usuario", "").strip().lower()
        email   = request.form.get("email",   "").strip().lower()

        if not entrada or not email:
            msg = "Todos los campos son obligatorios."
            return render_template("index.html", msg=msg)

        conn = get_connection()
        if conn:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT * FROM usuarios WHERE LOWER(email) = %s", (email,))
            usuario = cursor.fetchone()
            cursor.close()
            conn.close()

            if usuario:
                nombre   = (usuario["nombre"]   or "").strip().lower()
                apellido = (usuario["apellido"] or "").strip().lower()

                formas_validas = [nombre]
                if apellido:
                    formas_validas.append(f"{nombre} {apellido}")

                if entrada in formas_validas:
                    session["usuario_id"]     = usuario["id"]
                    session["usuario_nombre"] = usuario["nombre"]
                    return redirect(url_for("notas_page"))
                else:
                    msg = "Usuario o email incorrecto."
            else:
                msg = "Usuario o email incorrecto."
        else:
            msg = "Error de conexión con la base de datos."

    return render_template("index.html", msg=msg)
=======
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
>>>>>>> d2022117852edcd64304cd17ecff6499ea108f72

@app.route('/notas')
def notas_page():
    if 'loggedin' not in session:
        return redirect(url_for('login'))
    return render_template('NoteMint.html', usuario=session['nombre'])

<<<<<<< HEAD
@app.route("/register", methods=["GET", "POST"])
def register():
    msg = ""
    if request.method == "POST":
        nombre   = request.form.get("usuario",  "").strip()
        apellido = request.form.get("lastname", "").strip() or None
        email    = request.form.get("email",    "").strip().lower()

        if not nombre or not email:
            msg = "Nombre y email son obligatorios."
        else:
            conn = get_connection()
            if conn:
                cursor = conn.cursor(dictionary=True)
                cursor.execute("SELECT id FROM usuarios WHERE LOWER(email) = %s", (email,))
                if cursor.fetchone():
                    msg = "Ese email ya está registrado."
                    cursor.close()
                    conn.close()
                else:
                    try:
                        cursor.execute(
                            "INSERT INTO usuarios (nombre, apellido, email) VALUES (%s, %s, %s)",
                            (nombre, apellido, email)
                        )
                        conn.commit()
                        nuevo_id = cursor.lastrowid
                        session["usuario_id"]     = nuevo_id
                        session["usuario_nombre"] = nombre
                        return redirect(url_for("notas_page"))
                    except Exception as e:
                        print(f"[REGISTER ERROR] {e}")
                        msg = "Error al registrar. Intenta de nuevo."
                    finally:
                        cursor.close()
                        conn.close()
            else:
                msg = "Error de conexión con la base de datos."

    return render_template("registro.html", msg=msg)


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

# ══════════════════════════════════════════════════════════════════════════════
#   RUTAS DE NOTAS
# ══════════════════════════════════════════════════════════════════════════════

@app.route("/notas")
def notas_page():
    if not logueado():
        return redirect(url_for("login"))
    return render_template("NoteMint.html", usuario=session.get("usuario_nombre", ""))


@app.route("/notas/nueva", methods=["POST"])
def nueva_nota():
    if not logueado():
        return jsonify({"error": "no autorizado"}), 401

    titulo    = request.form.get("titulo",    "").strip()
    contenido = request.form.get("contenido", "").strip()

    if not titulo:
        return jsonify({"error": "El título es obligatorio"}), 400

    conn = get_connection()
    if conn:
        cursor = conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO notas (usuario_id, titulo, contenido) VALUES (%s, %s, %s)",
                (session["usuario_id"], titulo, contenido)
            )
            conn.commit()
            return jsonify({"ok": True, "id": cursor.lastrowid})
        except Exception as e:
            print(f"[NOTA ERROR] {e}")
            return jsonify({"error": "No se pudo guardar la nota"}), 500
        finally:
            cursor.close()
            conn.close()

    return jsonify({"error": "Error de conexión"}), 500


@app.route("/notas/eliminar/<int:nota_id>", methods=["POST"])
def eliminar_nota(nota_id):
    if not logueado():
        return jsonify({"error": "no autorizado"}), 401

    conn = get_connection()
    if conn:
        cursor = conn.cursor()
        try:
            cursor.execute(
                "DELETE FROM notas WHERE id = %s AND usuario_id = %s",
                (nota_id, session["usuario_id"])
            )
            conn.commit()
            return jsonify({"ok": True})
        except Exception as e:
            print(f"[ELIMINAR ERROR] {e}")
            return jsonify({"error": "No se pudo eliminar la nota"}), 500
        finally:
            cursor.close()
            conn.close()

    return jsonify({"error": "Error de conexión"}), 500


@app.route("/notas/json")
def notas_json():
    if not logueado():
        return jsonify({"error": "no autorizado"}), 401

    conn = get_connection()
    if conn:
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(
                "SELECT id, titulo, contenido, fecha_creacion FROM notas WHERE usuario_id = %s ORDER BY fecha_creacion DESC",
                (session["usuario_id"],)
            )
            rows = cursor.fetchall()
            for row in rows:
                if row["fecha_creacion"]:
                    row["fecha_creacion"] = row["fecha_creacion"].strftime("%Y-%m-%d %H:%M:%S")
            return jsonify(rows)
        except Exception as e:
            print(f"[JSON ERROR] {e}")
            return jsonify([])
        finally:
            cursor.close()
            conn.close()

    return jsonify([])


@app.route("/notas/editar/<int:nota_id>", methods=["POST"])
def editar_nota(nota_id):
    if not logueado():
        return jsonify({"error": "no autorizado"}), 401

    titulo    = request.form.get("titulo",    "").strip()
    contenido = request.form.get("contenido", "").strip()

    if not titulo:
        return jsonify({"error": "El título es obligatorio"}), 400

    conn = get_connection()
    if conn:
        cursor = conn.cursor()
        try:
            cursor.execute(
                "UPDATE notas SET titulo = %s, contenido = %s WHERE id = %s AND usuario_id = %s",
                (titulo, contenido, nota_id, session["usuario_id"])
            )
            conn.commit()
            return jsonify({"ok": True})
        except Exception as e:
            print(f"[EDITAR ERROR] {e}")
            return jsonify({"error": "No se pudo editar la nota"}), 500
        finally:
            cursor.close()
            conn.close()

    return jsonify({"error": "Error de conexión"}), 500


@app.route("/home")
def index():
    return redirect(url_for("notas_page"))


if __name__ == "__main__":
    app.run(debug=True)
=======
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

app = app # Requerido por Vercel
>>>>>>> d2022117852edcd64304cd17ecff6499ea108f72
