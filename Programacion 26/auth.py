# from auth import bcrypt #modulo que se inastalo en requirements.txt para encriptar la contraseña
# import streamlit as st  
# from db import fetch_one, db_cur
# import getpass #devuelvo un valor aleatorio para que no se pueda descifrar la contraseña 

# def hash_password(password):
#     return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()). decode('utf-8') #conjuncion aleatoria 

# def verify_password(password, password_hash):
#     try:
#         return bcrypt.checkpw(password.encode('utf-8'), password_hash.encode('utf-8'))
#     except (ValueError, TypeError):
#         return False
    
# def create_user(nombre, apellido, email, password):
#     email = email.strip().lower()  # Normaliza el correo electrónico
#     if not nombre.strip() or not apellido.strip() or not email:
#         raise ValueError("complete el nombre, complete el apellido y el email")
#     if len (password)<8:
#         raise ValueError("La contraseña  tiene que tener al menos 8 caracteres.")
#     password_hash = hash_password(password)
#     sql = "INSERT INTO usuarios (nombre, apellido, email, password_hash) VALUES (%s, %s, %s, %s)"
#     params = (nombre, apellido, email, password_hash)
#     with db_cur(dictionary=False) as (_, cur):
#         cur.execute(sql, params)
#         return cur.lastrowid

import mysql.connector
from mysql.connector import Error
import bcrypt
import streamlit as st
from db import db_cursor, fetch_one


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(password: str, hashed: str) -> bool:
    if hashed.startswith("$2b$") or hashed.startswith("$2a$"):
        return bcrypt.checkpw(password.encode("utf-8"), hashed.encode("utf-8"))
    return password == hashed


def registrar_usuario(id_usuarios, nombre, apellido, email, residencia, domicilio, telefono, password, es_profesional=False, ids_oficios=None):
    try:
        with db_cursor(dictionary=False) as (_, cur):
            pw_hash = hash_password(password)
            sql_user = """
                INSERT INTO usuarios (id_usuarios, nombre, apellido, email, residencia, domicilio, telefono, password_hash)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """
            cur.execute(sql_user, (id_usuarios, nombre, apellido, email, residencia, domicilio, telefono, pw_hash))

            if es_profesional:
                cur.execute("INSERT INTO profesional (id_usuarios, disponible) VALUES (%s, TRUE)", (id_usuarios,))
                id_profesional = cur.lastrowid

                if ids_oficios:
                    sql_po = "INSERT INTO profesional_oficio (id_profesional, id_oficio) VALUES (%s, %s)"
                    for id_of in ids_oficios:
                        cur.execute(sql_po, (id_profesional, id_of))

        return True, "Registro exitoso. Ya podés iniciar sesión."
    except mysql.connector.IntegrityError as e:
        if "PRIMARY" in str(e) or "id_usuarios" in str(e):
            return False, "Ese número de DNI ya está registrado."
        elif "email" in str(e):
            return False, "El correo electrónico ya está registrado."
        elif "telefono" in str(e):
            return False, "El número de teléfono ya está registrado."
        return False, f"Error de integridad: {e}"
    except Error as e:
        return False, f"Error al registrar: {e}"


def autenticar_usuario(email, password):
    query = """
        SELECT u.*, p.id_profesional, p.disponible
        FROM usuarios u
        LEFT JOIN profesional p ON u.id_usuarios = p.id_usuarios
        WHERE u.email = %s
    """
    try:
        user = fetch_one(query, (email,))
    except Error as e:
        st.error(f"Error al autenticar: {e}")
        return None

    if user and verify_password(password, user["password_hash"]):
        user["rol"] = "profesional" if user["id_profesional"] is not None else "cliente"
        return user
    return None