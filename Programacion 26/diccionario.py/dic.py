import streamlit as st


st.write(st.session_state)

nombre = st.text_input("Ingrese su nombre")
apellido = st.text_input("Ingrese su apellido")

btn_ingresar_datos = st.button("Ingresar datos")

if btn_ingresar_datos:
    st.session_state["nombre"] = nombre
    st.session_state["apellido"] = apellido
    st.write(st.session_state)

btn_reiniciar = st.button("Reiniciar aplicacion")
if btn_reiniciar:    
    st.rerun()