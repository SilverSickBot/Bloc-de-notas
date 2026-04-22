from flask import Flask, render_template, request, redirect, url_for, session
from flask_mysqldb import MySQL
import MySQLdb.cursors
import MySQLdb.cursors, re, hashlib
print("flask ejecutado bien")
app = Flask(__name__)

app.secret_key = 'notemint08'

# conexion a mysql esto puedo cambiar si es remota
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root' #nombre del user
app.config['MYSQL_PASSWORD'] = '' #contraseña de user
app.config['MYSQL_DB'] = 'pruebaDeError' # nombre de la base de datos


mysql  = MySQL(app)


# nombre de la base de datos.
#*@app.route('/pruebaDeError/', methods=['GET', 'POST'])
@app.route('/')
def login():
    #mensaje de error
    msg = 'Error en la conexion'
    return render_template('index.html', msg=msg)



# registro
@app.route('/register/')
def register():
    msg = 'Error en la conexion'
    return render_template('registro.html', msg=msg)