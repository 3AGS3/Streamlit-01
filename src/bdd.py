"""
titulo: módulo de gestión de base de datos
autor: alejandro.gonzalez
fecha: 05.11.2025
descripcion: maneja usuarios en SQLite con TDD
"""

import sqlite3
from typing import Optional, List


class GestorBDD:
    """Gestiona operaciones de base de datos para usuarios"""
    
    def __init__(self, ruta_bd: str = "users.db"):
        """Inicializa el gestor de base de datos."""
        self.ruta_bd = ruta_bd
        self.crear_tabla()
    
    def obtener_conexion(self) -> sqlite3.Connection:
        """Crea y devuelve una conexión a la base de datos."""
        conn = sqlite3.connect(self.ruta_bd)
        conn.row_factory = sqlite3.Row
        return conn
    
    def crear_tabla(self) -> None:
        """Crea la tabla de usuarios si no existe"""
        conn = self.obtener_conexion()
        cursor = conn.cursor()
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                email TEXT
            )
        """)
        
        conn.commit()
        conn.close()
    
    def usuario_existe(self, nombre_usuario: str) -> bool:
        """Verifica si un usuario existe en la base de datos."""
        if not nombre_usuario:
            return False
            
        conn = self.obtener_conexion()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM users WHERE username = ?", (nombre_usuario,))
        count = cursor.fetchone()[0]
        conn.close()
        
        return count > 0
    
    def agregar_usuario(self, nombre_usuario: str, password: str, email: str = None) -> bool:
        """Añade un nuevo usuario a la base de datos."""
        if not nombre_usuario or not password:
            raise ValueError("Usuario y contraseña requeridos")
        
        # Verificar si el usuario ya existe
        if self.usuario_existe(nombre_usuario):
            return False
        
        try:
            conn = self.obtener_conexion()
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO users (username, password, email) VALUES (?, ?, ?)",
                (nombre_usuario, password, email)
            )
            conn.commit()
            conn.close()
            return True
        except:
            return False
    
    def obtener_usuario(self, nombre_usuario: str) -> Optional[dict]:
        """Obtiene los datos de un usuario de la base de datos."""
        if not nombre_usuario:
            return None
            
        conn = self.obtener_conexion()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE username = ?", (nombre_usuario,))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return {
                "id": row["id"],
                "username": row["username"],
                "password": row["password"],
                "email": row["email"]
            }
        return None
    
    def eliminar_usuario(self, nombre_usuario: str) -> bool:
        """Elimina un usuario de la base de datos."""
        if not self.usuario_existe(nombre_usuario):
            return False
        
        conn = self.obtener_conexion()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM users WHERE username = ?", (nombre_usuario,))
        conn.commit()
        conn.close()
        return True
    
    def limpiar_usuarios(self) -> None:
        """Elimina todos los usuarios de la base de datos."""
        conn = self.obtener_conexion()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM users")
        conn.commit()
        conn.close()
