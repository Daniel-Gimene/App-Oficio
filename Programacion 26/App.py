import streamlit as st
from mysql.connector import Error
from db import fetch_one, fetch_all
from auth import verify_password, registrar_usuario
from views.catalogo import mostrar_oficios

st.set_page_config(
    page_title="Oficios",
    page_icon="🧰",
    layout="wide"
)


def obtener_oficios_registro():
    try:
        return fetch_all("SELECT id_oficio, nombre_oficio FROM oficios ORDER BY nombre_oficio;")
    except Error as e:
        st.error(f"Error al cargar oficios: {e}")
        return []


def inicio_sesion_usuario():
    with st.container(border=True):
        with st.form("form_login"):
            correo_usuario = st.text_input("Correo Electrónico:", max_chars=100)
            password = st.text_input("Contraseña:", type="password", icon=":material/security:", key="password_login" )
            btn_iniciar_sesion = st.form_submit_button(
                "Iniciar Sesión",
                type="primary",
                use_container_width=True,
                icon=":material/login:"
            )

        if btn_iniciar_sesion:
            if not correo_usuario or not password:
                st.warning("Por favor complete todos los campos.")
                return

            consulta = """
                SELECT u.id_usuarios, u.nombre, u.apellido, u.residencia, u.password_hash,
                       p.id_profesional, p.disponible
                FROM usuarios u
                LEFT JOIN profesional p ON u.id_usuarios = p.id_usuarios
                WHERE u.email = %s;
            """
            dict_usuario = fetch_one(consulta, (correo_usuario.strip(),))

            if dict_usuario and verify_password(password, dict_usuario.get("password_hash", "")):
                dict_usuario.pop("password_hash", None)
                dict_usuario["rol"] = "profesional" if dict_usuario["id_profesional"] is not None else "cliente"
                st.session_state["usuario"] = dict_usuario
                st.session_state["vista"] = "oficios"
                st.rerun()
            else:
                st.error("Las credenciales ingresadas son incorrectas.")


def registro_usuario():
    with st.container(border=True):
        tipo_cuenta = st.radio(
            "¿Cómo querés registrarte?",
            options=["Cliente", "Profesional"],
            horizontal=True
        )
        es_prof = tipo_cuenta.startswith("Profesional")

        mapa_oficios = {}
        if es_prof:
            oficios_disp = obtener_oficios_registro()
            mapa_oficios = {o["nombre_oficio"]: o["id_oficio"] for o in oficios_disp}

        with st.form("form_registro"):
            col_dni, col_tel = st.columns(2)
            with col_dni:
                dni = st.number_input("DNI (sin puntos):", min_value=1000000, max_value=99999999, step=1)
            with col_tel:
                telefono = st.text_input("Teléfono:", max_chars=15)

            col_nombre, col_apellido = st.columns(2)
            with col_nombre:
                nombre = st.text_input("Nombre:")
            with col_apellido:
                apellido = st.text_input("Apellido:")

            email = st.text_input("Email:", max_chars=100)

            col_residencia, col_domicilio = st.columns(2)
            with col_residencia:
                residencia = st.text_input("Localidad / Residencia:")
            with col_domicilio:
                domicilio = st.text_input("Domicilio:")

            oficios_seleccionados = []
            if es_prof:
                oficios_seleccionados = st.multiselect(
                    "Seleccioná tu profesión / oficio:",
                    options=list(mapa_oficios.keys()),
                    placeholder="Elegí uno o más oficios"
                )

            col_pass, col_conf_pass = st.columns(2)
            with col_pass:
                password = st.text_input(
                    "Contraseña:",
                    type="password",
                    icon=":material/security:",
                    key="password_registro"
                )
            with col_conf_pass:
                confirmar_password = st.text_input(
                    "Confirmar Contraseña:",
                    type="password",
                    icon=":material/security:",
                    key="confirmar_password_registro"
                )

            btn_registrarse = st.form_submit_button(
                "Registrarme como Profesional" if es_prof else "Registrarme como Cliente",
                type="primary",
                use_container_width=True,
                icon=":material/person_add:"
            )

        if btn_registrarse:
            if not all([dni, nombre, apellido, email, residencia, domicilio, telefono, password]):
                st.error("Todos los campos son obligatorios.")
            elif es_prof and not oficios_seleccionados:
                st.error("Como profesional debés seleccionar al menos un oficio.")
            elif password != confirmar_password:
                st.error("Las contraseñas no coinciden.")
            else:
                ids_sel = [mapa_oficios[nom] for nom in oficios_seleccionados] if es_prof else None
                ok, mensaje = registrar_usuario(
                    int(dni),
                    nombre.strip(),
                    apellido.strip(),
                    email.strip(),
                    residencia.strip(),
                    domicilio.strip(),
                    telefono.strip(),
                    password,
                    es_profesional=es_prof,
                    ids_oficios=ids_sel
                )
                if ok:
                    st.success(mensaje)
                else:
                    st.error(mensaje)


def main_inicio_registro():
    _, col_central, _ = st.columns([1, 2, 1])
    with col_central:
        st.markdown("<h2 style='text-align: center;'>🧰 Bienvenido a Oficios</h2>", unsafe_allow_html=True)
        login_tab, register_tab = st.tabs(["Iniciar Sesión", "Registrarse"])

        with login_tab:
            inicio_sesion_usuario()
        with register_tab:
            registro_usuario()



if "usuario" not in st.session_state:
    st.session_state.usuario = None
if "vista" not in st.session_state:
    st.session_state.vista = "inicio"

if st.session_state.usuario is None or st.session_state.vista == "inicio":
    main_inicio_registro()
else:
    mostrar_oficios()