"""
titulo: aplicación Streamlit con sistema de autenticación
autor: alejandro.gonzalez
fecha: 05.11.2025
descripcion: aplicación Streamlit con sistema de autenticación usando TDD.
"""

import streamlit as st
from src.autenticacion import GestorAutenticacion
from src.bdd import GestorBDD


# Configuración de la página
st.set_page_config(
    page_title="Sistema de Autenticación",
    page_icon="🔐",
    layout="centered"
)

# Inicializar gestores
@st.cache_resource
def inicializar_gestores():
    """Inicializa los gestores de BD y autenticación"""
    bdd = GestorBDD("users.db")
    auth = GestorAutenticacion(bdd)
    return auth

auth = inicializar_gestores()


# Inicializar session_state
if 'logged_in' not in st.session_state:
    st.session_state['logged_in'] = False
    st.session_state['username'] = None
    st.session_state['mostrar_registro'] = False


def mostrar_login():
    """Muestra el formulario de login"""
    st.title("🔐 Sistema de Autenticación")
    st.subheader("Iniciar Sesión")
    
    with st.form("login_form"):
        usuario = st.text_input("Usuario")
        password = st.text_input("Contraseña", type="password")
        submit = st.form_submit_button("Iniciar Sesión")
        
        if submit:
            if usuario and password:
                exito, mensaje = auth.login_usuario(usuario, password)
                
                if exito:
                    st.session_state['logged_in'] = True
                    st.session_state['username'] = usuario
                    st.success(mensaje)
                    st.rerun()
                else:
                    st.error(mensaje)
            else:
                st.warning("Por favor completa todos los campos")
    
    st.markdown("---")
    
    # Botón para ir a registro
    if st.button("¿No tienes cuenta? Regístrate aquí"):
        st.session_state['mostrar_registro'] = True
        st.rerun()


def mostrar_registro():
    """Muestra el formulario de registro"""
    st.title("📝 Registro de Usuario")
    st.subheader("Crear Nueva Cuenta")
    
    with st.form("registro_form"):
        usuario = st.text_input("Usuario (mínimo 3 caracteres)")
        email = st.text_input("Email (opcional)")
        password = st.text_input("Contraseña (mínimo 4 caracteres)", type="password")
        password_confirm = st.text_input("Confirmar Contraseña", type="password")
        submit = st.form_submit_button("Registrar")
        
        if submit:
            if usuario and password and password_confirm:
                # Verificar que las contraseñas coincidan
                if password != password_confirm:
                    st.error("Las contraseñas no coinciden")
                else:
                    exito, mensaje = auth.registrar_usuario(usuario, password, email)
                    
                    if exito:
                        st.success(mensaje)
                        st.info("Ahora puedes iniciar sesión")
                        # Esperar 2 segundos y volver al login
                        import time
                        time.sleep(2)
                        st.session_state['mostrar_registro'] = False
                        st.rerun()
                    else:
                        st.error(mensaje)
            else:
                st.warning("Por favor completa todos los campos obligatorios")
    
    st.markdown("---")
    
    # Botón para volver al login
    if st.button("← Volver al inicio de sesión"):
        st.session_state['mostrar_registro'] = False
        st.rerun()


def mostrar_dashboard():
    """Muestra el dashboard para usuarios autenticados"""
    st.title("🎉 ¡Bienvenido!")
    st.success(f"Has iniciado sesión como: **{st.session_state['username']}**")
    
    st.markdown("---")
    
    # Contenido del dashboard
    st.subheader("📊 Panel de Control")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Usuario", st.session_state['username'])
    
    with col2:
        st.metric("Estado", "Activo", delta="✓")
    
    with col3:
        st.metric("Sesión", "Iniciada", delta="🔓")
    
    st.markdown("---")
    
    # Sección de datos del usuario
    with st.expander("🔍 Ver mis datos"):
        usuario_data = auth.bdd.obtener_usuario(st.session_state['username'])
        if usuario_data:
            st.json({
                "ID": usuario_data['id'],
                "Usuario": usuario_data['username'],
                "Email": usuario_data['email'] if usuario_data['email'] else "No especificado",
                "Password": "****** (hasheada por seguridad)"
            })
    
    st.markdown("---")
    
    # Botón de cerrar sesión
    if st.button("🚪 Cerrar Sesión"):
        st.session_state['logged_in'] = False
        st.session_state['username'] = None
        st.success("Sesión cerrada exitosamente")
        st.rerun()


# ========== LÓGICA PRINCIPAL ==========

def main():
    """Función principal de la aplicación"""
    
    if st.session_state['logged_in']:
        # Usuario autenticado - mostrar dashboard
        mostrar_dashboard()
    else:
        # Usuario no autenticado
        if st.session_state['mostrar_registro']:
            # Mostrar formulario de registro
            mostrar_registro()
        else:
            # Mostrar formulario de login
            mostrar_login()


if __name__ == "__main__":
    main()
