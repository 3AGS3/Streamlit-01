"""
titulo: módulo de autenticación
autor: alejandro.gonzalez
fecha: 05.11.2025
descripcion: Autenticación con TDD mediante hashlib.
"""

import hashlib
from typing import Tuple
from .bdd import GestorBDD


class GestorAutenticacion:
    """Gestiona la autenticación de usuarios"""
    
    def __init__(self, gestor_bdd: GestorBDD = None):
        """Inicializa el gestor de autenticación."""
        self.bdd = gestor_bdd if gestor_bdd else GestorBDD()
    
    def hashear_password(self, password: str) -> str:
        """Genera hash de contraseña."""
        if not password:
            raise ValueError("La contraseña no puede estar vacía")
        
        # Convertir a bytes y hacer hash SHA256
        password_bytes = password.encode('utf-8')
        hash_object = hashlib.sha256(password_bytes)
        password_hash = hash_object.hexdigest()
        
        return password_hash
    
    def verificar_password(self, password: str, password_hash: str) -> bool:
        """Verifica si una contraseña coincide con su hash."""
        if not password or not password_hash:
            return False
        
        try:
            # Hashear la contraseña ingresada y comparar
            hash_calculado = self.hashear_password(password)
            return hash_calculado == password_hash
        except:
            return False
    
    def registrar_usuario(self, nombre_usuario: str, password: str, email: str = None) -> Tuple[bool, str]:
        """Registra un nuevo usuario en el sistema."""
        # Validar nombre de usuario
        if not nombre_usuario or not nombre_usuario.strip():
            return False, "El nombre de usuario no puede estar vacío"
        
        if len(nombre_usuario) < 3:
            return False, "El nombre de usuario debe tener al menos 3 caracteres"
        
        # Validar contraseña
        if not password:
            return False, "La contraseña no puede estar vacía"
        
        if len(password) < 4:
            return False, "La contraseña debe tener al menos 4 caracteres"
        
        # Verificar si el usuario ya existe
        if self.bdd.usuario_existe(nombre_usuario):
            return False, "El nombre de usuario ya existe"
        
        # Hashear contraseña y añadir usuario
        try:
            password_hash = self.hashear_password(password)
            exito = self.bdd.agregar_usuario(nombre_usuario, password_hash, email)
            
            if exito:
                return True, "Usuario registrado exitosamente"
            else:
                return False, "Error al registrar usuario"
        except Exception as e:
            return False, f"Error: {str(e)}"
    
    def login_usuario(self, nombre_usuario: str, password: str) -> Tuple[bool, str]:
        """Autentica un usuario."""
        # Validaciones básicas
        if not nombre_usuario or not password:
            return False, "Usuario y contraseña son requeridos"
        
        # Obtener usuario de la base de datos
        usuario = self.bdd.obtener_usuario(nombre_usuario)
        
        if not usuario:
            return False, "Usuario o contraseña incorrectos"
        
        # Verificar contraseña
        if self.verificar_password(password, usuario["password"]):
            return True, "Login exitoso"
        else:
            return False, "Usuario o contraseña incorrectos"
    
    def validar_credenciales(self, nombre_usuario: str, password: str) -> bool:
        """Valida las credenciales de un usuario."""
        exito, _ = self.login_usuario(nombre_usuario, password)
        return exito
