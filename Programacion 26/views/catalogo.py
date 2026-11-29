from datetime import datetime
import streamlit as st
from mysql.connector import Error
from db import execute, fetch_all


def obtener_oficios():
    try:
        return fetch_all("SELECT id_oficio, nombre_oficio, descripcion FROM oficios ORDER BY nombre_oficio")
    except Error as e:
        st.error(f"Error al cargar oficios: {e}")
        return []


def buscar_profesionales_por_oficio(id_oficio=None, residencia_filtro=""):
    query = """
        SELECT 
            p.id_profesional,
            p.disponible,
            u.nombre,
            u.apellido,
            u.residencia,
            GROUP_CONCAT(o.nombre_oficio SEPARATOR ', ') AS rubros
        FROM profesional p
        INNER JOIN usuarios u ON p.id_usuarios = u.id_usuarios
        INNER JOIN profesional_oficio po ON p.id_profesional = po.id_profesional
        INNER JOIN oficios o ON po.id_oficio = o.id_oficio
        WHERE p.disponible = TRUE
    """
    params = []
    if id_oficio:
        query += " AND p.id_profesional IN (SELECT id_profesional FROM profesional_oficio WHERE id_oficio = %s)"
        params.append(id_oficio)
    if residencia_filtro.strip():
        query += " AND u.residencia LIKE %s"
        params.append(f"%{residencia_filtro.strip()}%")

    query += " GROUP BY p.id_profesional, p.disponible, u.nombre, u.apellido, u.residencia"

    try:
        return fetch_all(query, tuple(params))
    except Error as e:
        st.error(f"Error al buscar profesionales: {e}")
        return []


def crear_solicitud_presupuesto(id_profesional, id_usuario_cliente, detalle_trabajo):
    ahora = datetime.now()
    sql = """
        INSERT INTO presupuesto (id_profesional, id_usuarios, anio, mes, monto, observaciones)
        VALUES (%s, %s, %s, %s, %s, %s)
    """
    try:
        execute(sql, (id_profesional, id_usuario_cliente, ahora.year, ahora.month, 0.00, detalle_trabajo))
        return True
    except Error as e:
        st.error(f"Error al guardar solicitud: {e}")
        return False


def mostrar_oficios():
    user = st.session_state.usuario

    col_head, col_logout = st.columns([4, 1])
    with col_head:
        rol_texto = "Profesional" if user["rol"] == "profesional" else "cliente"
        st.title("🔨 Catálogo de Profesionales")
        st.caption(f"Sesión iniciada como: **{user['nombre']} {user['apellido']}** ({rol_texto}) | Localidad: {user['residencia']}")
    with col_logout:
        st.write("")
        if st.button("Cerrar Sesión", use_container_width=True):
            st.session_state.usuario = None
            st.session_state.vista = "inicio"
            st.rerun()

    st.divider()

    tab_catalogo, tab_presupuestos = st.tabs(["📋 Explorar Oficios", "💼 Mis Presupuestos Internos"])

    with tab_catalogo:
        oficios = obtener_oficios()

        col_f1, col_f2 = st.columns([2, 2])
        opciones_filtro = {"Todos los oficios": None}
        for o in oficios:
            opciones_filtro[o["nombre_oficio"]] = o["id_oficio"]

        with col_f1:
            oficio_elegido = st.selectbox("Filtrar por rubro:", list(opciones_filtro.keys()))
        with col_f2:
            ciudad_filtro = st.text_input("Filtrar por localidad:", placeholder="Ej: Castelli")

        id_oficio_sel = opciones_filtro[oficio_elegido]
        profesionales = buscar_profesionales_por_oficio(id_oficio_sel, ciudad_filtro)

        st.subheader(f"Profesional disponible ({len(profesionales)})")

        if not profesionales:
            st.info("No se encontraron profesionales con esos filtros.")
        else:
            cols = st.columns(2)
            for idx, prof in enumerate(profesionales):
                with cols[idx % 2]:
                    with st.container(border=True):
                        st.markdown(f"### {prof['nombre']} {prof['apellido']}")
                        st.markdown(f"**Oficios:** {prof['rubros']}")
                        st.markdown(f"**Zona:** {prof['residencia']}")
                        st.success("Disponible")

                        if user["rol"] == "cliente":
                            with st.expander("Solicitar presupuesto"):
                                with st.form(f"form_pres_{prof['id_profesional']}"):
                                    detalle = st.text_area("Describí el trabajo a realizar:", max_chars=250)
                                    enviar_sol = st.form_submit_button("Enviar solicitud en la app")
                                    if enviar_sol:
                                        if detalle.strip():
                                            if crear_solicitud_presupuesto(prof["id_profesional"], user["id_usuarios"], detalle):
                                                st.success("Solicitud registrada.")
                                        else:
                                            st.warning("Describí brevemente el trabajo.")

    with tab_presupuestos:
        st.subheader("Gestión de presupuestos")
        try:
            if user["rol"] == "cliente":
                datos = fetch_all("""
                    SELECT pr.id_presupuesto, pr.monto, pr.observaciones, pr.fecha_creacion,
                           u.nombre AS prof_nombre, u.apellido AS prof_apellido
                    FROM presupuesto pr
                    INNER JOIN profesional p ON pr.id_profesional = p.id_profesional
                    INNER JOIN usuarios u ON p.id_usuarios = u.id_usuarios
                    WHERE pr.id_usuarios = %s
                    ORDER BY pr.fecha_creacion DESC
                """, (user["id_usuarios"],))

                if not datos:
                    st.info("Aún no solicitaste presupuestos.")
                for d in datos:
                    with st.container(border=True):
                        estado = "Pendiente de cotización" if float(d["monto"]) == 0 else f"${d['monto']}"
                        st.write(f"**Profesional:** {d['prof_nombre']} {d['prof_apellido']} | **Monto:** {estado}")
                        st.write(f"**Detalle:** {d['observaciones']}")
                        st.caption(f"Fecha: {d['fecha_creacion']}")
            else:
                datos = fetch_all("""
                    SELECT pr.id_presupuesto, pr.monto, pr.observaciones, pr.fecha_creacion,
                           u.nombre AS cli_nombre, u.apellido AS cli_apellido, u.domicilio, u.residencia
                    FROM presupuesto pr
                    INNER JOIN usuarios u ON pr.id_usuarios = u.id_usuarios
                    WHERE pr.id_profesional = %s
                    ORDER BY pr.fecha_creacion DESC
                """, (user["id_profesional"],))

                if not datos:
                    st.info("No tenés solicitudes de presupuesto pendientes.")
                for d in datos:
                    with st.container(border=True):
                        st.write(f"**Cliente:** {d['cli_nombre']} {d['cli_apellido']} ({d['residencia']} - {d['domicilio']})")
                        st.write(f"**Trabajo solicitado:** {d['observaciones']}")
                        st.write(f"**Monto actual:** ${d['monto']}")
        except Error as e:
            st.error(f"Error al cargar presupuestos: {e}")