"""
titulo: tests para bdd.py
autor: alejandro.gonzalez
fecha: 05.11.2025
descripcion: tests para la base de datos siguiendo la metodología TDD.
"""

import pytest
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.bdd import GestorBDD


@pytest.fixture
def bdd():
    """Crea una base de datos de prueba"""
    gestor = GestorBDD("test_users.db")
    yield gestor
    gestor.limpiar_usuarios()
    if os.path.exists("test_users.db"):
        os.remove("test_users.db")


# ========== TESTS DE EXISTENCIA DE USUARIO ==========

def test_usuario_existe_false_si_no_existe(bdd):
    """Usuario inexistente debe retornar False"""
    assert bdd.usuario_existe("usuario_falso") == False


def test_usuario_existe_true_si_existe(bdd):
    """Usuario existente debe retornar True"""
    bdd.agregar_usuario("juan", "password123")
    assert bdd.usuario_existe("juan") == True


def test_usuario_existe_con_nombre_vacio(bdd):
    """Nombre vacío debe retornar False"""
    assert bdd.usuario_existe("") == False


# ========== TESTS DE AÑADIR USUARIO ==========

def test_agregar_usuario_exitoso(bdd):
    """Debe poder añadir usuario correctamente"""
    result = bdd.agregar_usuario("maria", "pass456")
    assert result == True
    assert bdd.usuario_existe("maria") == True


def test_agregar_usuario_con_email(bdd):
    """Debe poder añadir usuario con email"""
    result = bdd.agregar_usuario("pedro", "pass789", "pedro@example.com")
    assert result == True


def test_agregar_usuario_duplicado_retorna_false(bdd):
    """No debe permitir usuarios duplicados"""
    bdd.agregar_usuario("ana", "pass1")
    result = bdd.agregar_usuario("ana", "pass2")
    assert result == False


def test_agregar_usuario_sin_nombre_lanza_error(bdd):
    """Nombre vacío debe lanzar ValueError"""
    with pytest.raises(ValueError):
        bdd.agregar_usuario("", "password")


def test_agregar_usuario_sin_password_lanza_error(bdd):
    """Password vacía debe lanzar ValueError"""
    with pytest.raises(ValueError):
        bdd.agregar_usuario("carlos", "")


# ========== TESTS DE OBTENER USUARIO ==========

def test_obtener_usuario_existente(bdd):
    """Debe obtener datos de usuario existente"""
    bdd.agregar_usuario("luis", "mypass", "luis@example.com")
    usuario = bdd.obtener_usuario("luis")
    
    assert usuario is not None
    assert usuario["username"] == "luis"
    assert usuario["password"] == "mypass"
    assert usuario["email"] == "luis@example.com"


def test_obtener_usuario_inexistente_retorna_none(bdd):
    """Usuario inexistente debe retornar None"""
    usuario = bdd.obtener_usuario("noexiste")
    assert usuario is None


def test_obtener_usuario_con_nombre_vacio(bdd):
    """Nombre vacío debe retornar None"""
    usuario = bdd.obtener_usuario("")
    assert usuario is None


# ========== TESTS DE ELIMINAR USUARIO ==========

def test_eliminar_usuario_existente(bdd):
    """Debe poder eliminar usuario existente"""
    bdd.agregar_usuario("sofia", "pass123")
    result = bdd.eliminar_usuario("sofia")
    
    assert result == True
    assert bdd.usuario_existe("sofia") == False


def test_eliminar_usuario_inexistente_retorna_false(bdd):
    """Eliminar usuario inexistente debe retornar False"""
    result = bdd.eliminar_usuario("noexiste")
    assert result == False


# ========== TESTS DE LIMPIAR USUARIOS ==========

def test_limpiar_usuarios(bdd):
    """Debe eliminar todos los usuarios"""
    bdd.agregar_usuario("user1", "pass1")
    bdd.agregar_usuario("user2", "pass2")
    
    bdd.limpiar_usuarios()
    
    assert bdd.usuario_existe("user1") == False
    assert bdd.usuario_existe("user2") == False
