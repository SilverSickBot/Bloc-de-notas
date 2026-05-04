from flask import Flask, render_template, request, redirect, url_for, session
import mysql.connector
from mysql.connector import Error
import os
from dotenv import load_dotenv

from pathlib import Path
load_dotenv(Path(__file__).parent / ".env")

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "clave_secreta_segura_123")

# ── Conexión Railway MySQL ─────────────────────────────────────────────────────
def get_connection():
    try:
        conn = mysql.connector.connect(
            host     = os.getenv("MYSQLHOST",     "localhost"),
            port     = int(os.getenv("MYSQLPORT", 23423)),
            user     = os.getenv("MYSQLUSER",     "root"),
            password = os.getenv("MYSQLPASSWORD", "gSXeqMYcAthrrXFzzVrIpApMrdKRQDOL"),
            database = os.getenv("MYSQLDATABASE", "railway"),
        )
        return conn
    except Error as e:
        print(f"[DB ERROR] {e}")
        return None

# ── Helper sesión ──────────────────────────────────────────────────────────────
def logueado():
    return "usuario_id" in session

# ══════════════════════════════════════════════════════════════════════════════
#  AUTH
# ══════════════════════════════════════════════════════════════════════════════

@app.route("/", methods=["GET", "POST"])
@app.route("/login", methods=["GET", "POST"])
def login():
    msg = ""
    if request.method == "POST":
        nombre = request.form.get("usuario", "").strip()
        email  = request.form.get("email",   "").strip()

        conn = get_connection()
        if conn:
            cursor = conn.cursor(dictionary=True)
            cursor.execute(
                "SELECT * FROM usuarios WHERE email = %s AND nombre = %s",
                (email, nombre)
            )
            usuario = cursor.fetchone()
            cursor.close()
            conn.close()

            if usuario:
                session["usuario_id"]     = usuario["id"]
                session["usuario_nombre"] = usuario["nombre"]
                return redirect(url_for("index"))
            else:
                msg = "Usuario o email incorrecto."
        else:
            msg = "Error de conexión con la base de datos."

    return render_template("index.html", msg=msg)


@app.route("/register", methods=["GET", "POST"])
def register():
    msg = ""
    if request.method == "POST":
        nombre   = request.form.get("usuario",  "").strip()
        apellido = request.form.get("lastname", "").strip() or None
        email    = request.form.get("email",    "").strip()

        if not nombre or not email:
            msg = "Nombre y email son obligatorios."
        else:
            conn = get_connection()
            if conn:
                cursor = conn.cursor(dictionary=True)

                # Verificar si el email ya existe
                cursor.execute("SELECT id FROM usuarios WHERE email = %s", (email,))
                if cursor.fetchone():
                    msg = "Ese email ya está registrado."
                else:
                    cursor.execute(
                        "INSERT INTO usuarios (nombre, apellido, email) VALUES (%s, %s, %s)",
                        (nombre, apellido, email)
                    )
                    conn.commit()
                    nuevo_id = cursor.lastrowid
                    session["usuario_id"]     = nuevo_id
                    session["usuario_nombre"] = nombre
                    cursor.close()
                    conn.close()
                    return redirect(url_for("notas_page"))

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
#  NOTAS
# ══════════════════════════════════════════════════════════════════════════════

@app.route("/notas")
def notas_page():
    if not logueado():
        return redirect(url_for("login"))
    return render_template("NoteMint.html", usuario=session.get("usuario_nombre", ""))

@app.route("/notas/eliminar/<int:nota_id>", methods=["POST"])
def eliminar_nota(nota_id):
    if not logueado():
        return {"error": "no autorizado"}, 401

    conn = get_connection()
    if conn:
        cursor = conn.cursor()
        cursor.execute(
            "DELETE FROM notas WHERE id = %s AND usuario_id = %s",
            (nota_id, session["usuario_id"])
        )
        conn.commit()
        cursor.close()
        conn.close()

    return {"ok": True}


@app.route("/notas/nueva", methods=["POST"])
def nueva_nota():
    if not logueado():
        return {"error": "no autorizado"}, 401

    titulo    = request.form.get("titulo",    "").strip()
    contenido = request.form.get("contenido", "").strip()

    print(f"[FORM] titulo='{titulo}' contenido='{contenido}'")

    if titulo:
        conn = get_connection()
        if conn:
            cursor = conn.cursor()
            try:
                cursor.execute(
                    "INSERT INTO notas (usuario_id, titulo, contenido) VALUES (%s, %s, %s)",
                    (session["usuario_id"], titulo, contenido)
                )
                conn.commit()
                print(f"[NOTA] Guardada id={cursor.lastrowid}")
            except Exception as e:
                print(f"[NOTA ERROR] {e}")
            cursor.close()
            conn.close()

    return {"ok": True}



@app.route("/notas/json")
def notas_json():
    if not logueado():
        return {"error": "no autorizado"}, 401

    conn = get_connection()
    notas = []
    if conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT id, titulo, contenido, fecha_creacion FROM notas WHERE usuario_id = %s ORDER BY fecha_creacion DESC",
            (session["usuario_id"],)
        )
        rows = cursor.fetchall()
        cursor.close()
        conn.close()

        for row in rows:
            if row["fecha_creacion"]:
                row["fecha_creacion"] = row["fecha_creacion"].strftime("%Y-%m-%d %H:%M:%S")
            notas.append(row)

    return notas
@app.route("/notas/editar/<int:nota_id>", methods=["POST"])
def editar_nota(nota_id):
    if not logueado():
        return {"error": "no autorizado"}, 401

    titulo    = request.form.get("titulo",    "").strip()
    contenido = request.form.get("contenido", "").strip()

    if titulo:
        conn = get_connection()
        if conn:
            cursor = conn.cursor()
            try:
                cursor.execute(
                    "UPDATE notas SET titulo = %s, contenido = %s WHERE id = %s AND usuario_id = %s",
                    (titulo, contenido, nota_id, session["usuario_id"])
                )
                conn.commit()
                print(f"[NOTA] Actualizada id={nota_id}")
            except Exception as e:
                print(f"[EDITAR ERROR] {e}")
            cursor.close()
            conn.close()

    return {"ok": True}

# ══════════════════════════════════════════════════════════════════════════════
#  INDEX redirect
# ══════════════════════════════════════════════════════════════════════════════

@app.route("/home")
def index():
    if not logueado():
        return redirect(url_for("login"))
    return redirect(url_for("notas_page"))


if __name__ == "__main__":
    app.run(debug=True)