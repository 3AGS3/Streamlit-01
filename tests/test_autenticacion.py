"""
titulo: tests para autenticacion.py
autor: alejandro.gonzalez
fecha: 05.11.2025
descripcion: tests para la autenticacion siguiendo la metodología TDD.
"""

import pytest
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.autenticacion import GestorAutenticacion
from src.bdd import GestorBDD


@pytest.fixture
def auth():
    """Crea un gestor de autenticación con BD de prueba"""
    bdd = GestorBDD("test_auth.db")
    gestor = GestorAutenticacion(bdd)
    yield gestor
    bdd.limpiar_usuarios()
    if os.path.exists("test_auth.db"):
        os.remove("test_auth.db")


# ========== TESTS DE HASHEAR PASSWORD ==========

def test_hashear_password_genera_hash(auth):
    """Debe generar un hash válido"""
    password = "mipassword"
    hash_result = auth.hashear_password(password)
    
    assert hash_result is not None
    assert len(hash_result) > 0
    assert hash_result != password


def test_hashear_password_consistente(auth):
    """El mismo password debe generar el mismo hash"""
    password = "mipassword"
    hash1 = auth.hashear_password(password)
    hash2 = auth.hashear_password(password)
    
    assert hash1 == hash2


def test_hashear_password_vacia_lanza_error(auth):
    """Password vacía debe lanzar ValueError"""
    with pytest.raises(ValueError):
        auth.hashear_password("")


# ========== TESTS DE VERIFICAR PASSWORD ==========

def test_verificar_password_correcta(auth):
    """Debe verificar password correcta"""
    password = "mipassword"
    password_hash = auth.hashear_password(password)
    
    result = auth.verificar_password(password, password_hash)
    assert result == True


def test_verificar_password_incorrecta(auth):
    """Debe rechazar password incorrecta"""
    password = "mipassword"
    password_hash = auth.hashear_password(password)
    
    result = auth.verificar_password("otrapassword", password_hash)
    assert result == False


def test_verificar_password_vacia(auth):
    """Password vacía debe retornar False"""
    result = auth.verificar_password("", "hash_cualquiera")
    assert result == False


# ========== TESTS DE REGISTRAR USUARIO ==========

def test_registrar_usuario_exitoso(auth):
    """Debe registrar usuario correctamente"""
    exito, mensaje = auth.registrar_usuario("carlos", "password123")
    
    assert exito == True
    assert "exitosamente" in mensaje.lower()


def test_registrar_usuario_con_email(auth):
    """Debe registrar usuario con email"""
    exito, mensaje = auth.registrar_usuario("maria", "pass456", "maria@example.com")
    
    assert exito == True


def test_registrar_usuario_duplicado(auth):
    """No debe permitir usuarios duplicados"""
    auth.registrar_usuario("luis", "pass123")
    exito, mensaje = auth.registrar_usuario("luis", "pass456")
    
    assert exito == False
    assert "existe" in mensaje.lower()


def test_registrar_usuario_nombre_vacio(auth):
    """Nombre vacío debe fallar"""
    exito, mensaje = auth.registrar_usuario("", "password")
    
    assert exito == False
    assert "vacío" in mensaje.lower()


def test_registrar_usuario_nombre_corto(auth):
    """Nombre muy corto debe fallar"""
    exito, mensaje = auth.registrar_usuario("ab", "password")
    
    assert exito == False
    assert "3 caracteres" in mensaje.lower()


def test_registrar_usuario_password_vacia(auth):
    """Password vacía debe fallar"""
    exito, mensaje = auth.registrar_usuario("ana", "")
    
    assert exito == False
    assert "vacía" in mensaje.lower()


def test_registrar_usuario_password_corta(auth):
    """Password muy corta debe fallar"""
    exito, mensaje = auth.registrar_usuario("sofia", "123")
    
    assert exito == False
    assert "4 caracteres" in mensaje.lower()


# ========== TESTS DE LOGIN USUARIO ==========

def test_login_usuario_exitoso(auth):
    """Debe hacer login correctamente"""
    auth.registrar_usuario("diana", "mypassword")
    exito, mensaje = auth.login_usuario("diana", "mypassword")
    
    assert exito == True
    assert "exitoso" in mensaje.lower()


def test_login_usuario_password_incorrecta(auth):
    """Debe rechazar password incorrecta"""
    auth.registrar_usuario("roberto", "correctpass")
    exito, mensaje = auth.login_usuario("roberto", "wrongpass")
    
    assert exito == False
    assert "incorrectos" in mensaje.lower()


def test_login_usuario_inexistente(auth):
    """Debe rechazar usuario inexistente"""
    exito, mensaje = auth.login_usuario("noexisto", "password")
    
    assert exito == False
    assert "incorrectos" in mensaje.lower()


def test_login_usuario_sin_datos(auth):
    """Debe rechazar si faltan datos"""
    exito, mensaje = auth.login_usuario("", "")
    
    assert exito == False
    assert "requeridos" in mensaje.lower()


# ========== TESTS DE VALIDAR CREDENCIALES ==========

def test_validar_credenciales_correctas(auth):
    """Debe validar credenciales correctas"""
    auth.registrar_usuario("pedro", "password123")
    result = auth.validar_credenciales("pedro", "password123")
    
    assert result == True


def test_validar_credenciales_incorrectas(auth):
    """Debe rechazar credenciales incorrectas"""
    auth.registrar_usuario("juan", "password123")
    result = auth.validar_credenciales("juan", "wrongpassword")
    
    assert result == False
