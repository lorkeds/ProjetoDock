from flask import Flask, request, jsonify
from flask_cors import CORS
import mysql.connector
import os
import time

app = Flask(__name__)
CORS(app)

def get_db_connection():
    for i in range(20):
        try:
            connection = mysql.connector.connect(
                host='db',
                user='user_tads',
                password='userpassword',
                database='db_users'
            )
            return connection
        except mysql.connector.Error as err:
            print(f"Tentando conectar ao MySQL ({i+1}/20)...", flush=True)
            time.sleep(3)
    return None

# Criar a tabela de forma garantida na inicialização
time.sleep(5) # Espera um pouco o banco respirar
db = get_db_connection()
if db:
    try:
        cursor = db.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(255) NOT NULL,
                email VARCHAR(255) NOT NULL
            )
        """)
        db.commit()
        print("Tabela 'users' verificada/criada com sucesso!", flush=True)
    except Exception as e:
        print(f"Erro ao criar tabela: {e}", flush=True)
    finally:
        db.close()

@app.route('/users', methods=['POST'])
def create_user():
    try:
        data = request.json
        name = data.get('name')
        email = data.get('email')
        
        db = get_db_connection()
        cursor = db.cursor()
        cursor.execute("INSERT INTO users (name, email) VALUES (%s, %s)", (name, email))
        db.commit()
        db.close()
        return jsonify({"message": "Usuário criado!"}), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/users', methods=['GET'])
def get_users():
    try:
        db = get_db_connection()
        cursor = db.cursor()
        cursor.execute("SELECT id, name, email FROM users")
        result = cursor.fetchall()
        db.close()
        users = [{"id": r[0], "name": r[1], "email": r[2]} for r in result]
        return jsonify(users), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)