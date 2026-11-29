import streamlit as st
from mysql.connector import Error
from auth import autenticar_usuario, registrar_usuario
from db import fetch_all


def obtener_oficios_lista():
    try:
        return fetch_all("SELECT id_oficio, nombre_oficio FROM oficios ORDER BY nombre_oficio")
    except Error as e:
        st.error(f"Error al cargar oficios: {e}")
        return []


def mostrar_inicio():
    st.title("🛠️ Oficios del Hogar")
    st.write("Conectá con trabajadores de confianza sin salir de casa.")
    st.divider()

    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("🔑 Iniciar Sesión", use_container_width=True, type="primary" if st.session_state.modo_auth == "login" else "secondary"):
            st.session_state.modo_auth = "login"
            st.rerun()
    with col2:
        if st.button("🏠 Registro Cliente", use_container_width=True, type="primary" if st.session_state.modo_auth == "reg_cliente" else "secondary"):
            st.session_state.modo_auth = "reg_cliente"
            st.rerun()
    with col3:
        if st.button("👷 Registro Profesional", use_container_width=True, type="primary" if st.session_state.modo_auth == "reg_profesional" else "secondary"):
            st.session_state.modo_auth = "reg_profesional"
            st.rerun()

    st.write("")

    if st.session_state.modo_auth == "login":
        with st.container(border=True):
            st.subheader("Iniciar Sesión")
            with st.form("form_login"):
                email = st.text_input("Correo electrónico")
                password = st.text_input("Contraseña", type="password")
                submit = st.form_submit_button("Ingresar a los Oficios", type="primary")

                if submit:
                    if not email or not password:
                        st.warning("Completá correo y contraseña.")
                    else:
                        user = autenticar_usuario(email, password)
                        if user:
                            st.session_state.usuario = user
                            st.session_state.vista = "oficios"
                            st.rerun()
                        else:
                            st.error("Credenciales incorrectas.")

    elif st.session_state.modo_auth == "reg_cliente": #almacenar variables cuando se inica la aplicacion
        with st.container(border=True):
            st.subheader("Registro - Persona de la Casa")
            with st.form("form_reg_cliente"):
                c1, c2 = st.columns(2)
                dni = c1.number_input("DNI (sin puntos) *", min_value=1000000, max_value=99999999, step=1)
                telefono = c2.text_input("Teléfono *")
                nombre = c1.text_input("Nombre *")
                apellido = c2.text_input("Apellido *")
                email = c1.text_input("Correo electrónico *")
                residencia = c2.text_input("Ciudad / Localidad *")
                domicilio = st.text_input("Domicilio (Calle y número) *")
                password = st.text_input("Contraseña *", type="password")

                submit = st.form_submit_button("Crear cuenta de cliente", type="primary")
                if submit:
                    if not all([dni, nombre, apellido, email, telefono, residencia, domicilio, password]):
                        st.warning("Todos los campos marcados con * son obligatorios.")
                    else:
                        ok, msg = registrar_usuario(int(dni), nombre, apellido, email, residencia, domicilio, telefono, password, es_profesional=False)
                        if ok:
                            st.success(msg)
                            st.session_state.modo_auth = "login"
                        else:
                            st.error(msg)

    elif st.session_state.modo_auth == "reg_profesional":
        with st.container(border=True):
            st.subheader("Registro   Profesional de Oficios")
            oficios_disp = obtener_oficios_lista()
            mapa_oficios = {o["nombre_oficio"]: o["id_oficio"] for o in oficios_disp}

            with st.form("form_reg_prof"):
                c1, c2 = st.columns(2)
                dni = c1.number_input("DNI (sin puntos) *", min_value=1000000, max_value=99999999, step=1)
                telefono = c2.text_input("Teléfono *")
                nombre = c1.text_input("Nombre *")
                apellido = c2.text_input("Apellido *")
                email = c1.text_input("Correo electrónico *")
                residencia = c2.text_input("Ciudad  *")
                domicilio = st.text_input("Domicilio *")

                oficios_seleccionados = st.multiselect(
                    "Seleccioná tus oficios *",
                    options=list(mapa_oficios.keys()),
                )
                password = st.text_input("Contraseña *", type="password")

                submit = st.form_submit_button("Registrarme como Profesional", type="primary")
                if submit:
                    if not all([dni, nombre, apellido, email, telefono, residencia, domicilio, password]) or not oficios_seleccionados:
                        st.warning("Completá todos los campos y seleccioná al menos un oficio.")
                    else:
                        ids_sel = [mapa_oficios[nom] for nom in oficios_seleccionados]
                        ok, msg = registrar_usuario(
                            int(dni), nombre, apellido, email, residencia, domicilio, telefono, password,
                            es_profesional=True, ids_oficios=ids_sel,
                        )
                        if ok:
                            st.success(msg)
                            st.session_state.modo_auth = "login"
                        else:
                            st.error(msg)