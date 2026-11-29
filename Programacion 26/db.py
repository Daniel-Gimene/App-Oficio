import os
from contextlib import contextmanager
import mysql.connector
import pandas as pd
import streamlit as st
os.getenv(".streamlit/secrets.toml")

def get_db_config():
    try:
        if "mysql" in st.secrets:
            cfg = dict(st.secrets["mysql"])
        else:
            cfg = {}
    except Exception:
        cfg = {}

    if cfg:
        return {
            "host": cfg.get("host", "localhost"),
            "port": int(cfg.get("port", 3306)),
            "database": cfg.get("database", "oficios_26"),
            "user": cfg.get("user") or cfg.get("username"),
            "password": cfg.get("password"),
            "autocommit": False, #es false porque  
        }
    return {}
#width significa que es adentro de algoo
def get_connection():
    return mysql.connector.connect(**get_db_config())
print (get_connection())

@contextmanager
def db_cursor(dictionary=True):   
    conn = get_connection() 
    cur = conn.cursor(dictionary=dictionary) #cursor es la forma en la  que se devuelven los datos
    try:
        yield conn, cur
        conn.commit() 
    except Exception:
        conn.rollback() #vuelve para atras
        raise
    finally:
        cur.close()
        conn.close() #se ciera la coenxion es importante para que no se quede abierta y se sature el servidor


def execute(sql, params=None): #execute sirve para verifica la ultima fila insertada, update o delete
    #params sirve para pasar parametros a la consulta sql, #sql la consulta como cadena de caracter y pamrs son lo que concluyen con la consulta
                                #por ejemplo si se quiere hacer un insert o update
    with db_cursor(dictionary=False) as (_, cur):
        cur.execute(sql, params or ())
        return cur.lastrowid #muestra el ultimo id dato  insertado


def execute_many(sql, params_list):
    with db_cursor(dictionary=False) as (_, cur):
        cur.executemany(sql, params_list)
        return cur.lastrowid #sirve para verificar varias filas con datos que le ingrese, todos los datos que le pase.
         
       
def fetch_all(sql, params=None):
    with db_cursor(dictionary=True) as (_, cur):
        cur.execute(sql, params or ())
        return cur.fetchall() #significa que devuelve todos los registros
    
def fetch_one(sql, params=None):
    with db_cursor(dictionary=True) as (_, cur):
        cur.execute(sql, params or ())
        return cur.fetchone() #es una dato cualquiera, no es el ultimo, es cualquiera.

consulta = "SELECT * FROM oficios WHERE id_oficio = %s"
parametro_id_oficio = st.number_input("Ingrese el ID del oficio: ", min_value=1)
parametro_tipo= st.text_input("Ingrese el tipo de oficio: ")
dict_fetch_one = fetch_one(consulta, (parametro_id_oficio,))
df_obtener_datos = pd.DataFrame([dict_fetch_one])  # Convertir el diccionario en un DataFrame #un da
print(dict_fetch_one)  #un dataframe es una tabla de datos, es una estructura de datos que permite almacenar y manipular datos de manera eficiente.

st.dataframe(df_obtener_datos)  # Mostrar el DataFrame en Streamlit