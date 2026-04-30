from dotenv import load_dotenv
import mysql.connector
import os

load_dotenv()

print("HOST:", os.getenv("MYSQLHOST"))
print("PORT:", os.getenv("MYSQLPORT"))
print("USER:", os.getenv("MYSQLUSER"))
print("PASS:", os.getenv("MYSQLPASSWORD"))
print("DB:  ", os.getenv("MYSQLDATABASE"))

try:
    conn = mysql.connector.connect(
        host=os.getenv("MYSQLHOST"),
        port=int(os.getenv("MYSQLPORT")),
        user=os.getenv("MYSQLUSER"),
        password=os.getenv("MYSQLPASSWORD"),
        database=os.getenv("MYSQLDATABASE"),
    )
    print("\n✅ Conexión exitosa!")
    conn.close()
except Exception as e:
    print("\n❌ Error:", e)