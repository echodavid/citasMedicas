"""
Implementación del patrón Singleton para la conexión a la base de datos.
Garantiza una única instancia de conexión durante toda la aplicación.

Patrón de diseño: Singleton
Principio SOLID: SRP - Responsabilidad única de gestionar conexión a BD
"""

import sqlite3
import threading
import logging
from typing import Optional
import os


class DatabaseConnection:
    """
    Implementación del patrón Singleton para conexión a base de datos SQLite.
    
    Garantiza que solo exista una instancia de conexión a la base de datos
    durante toda la ejecución de la aplicación, optimizando recursos.
    """
    
    _instance: Optional['DatabaseConnection'] = None
    _lock = threading.Lock()
    
    def __new__(cls, db_path: str = None):
        """
        Implementa el patrón Singleton con thread-safety.
        
        Args:
            db_path: Ruta al archivo de base de datos SQLite
        """
        if cls._instance is None:
            with cls._lock:
                # Double-check locking pattern
                if cls._instance is None:
                    cls._instance = super(DatabaseConnection, cls).__new__(cls)
                    cls._instance._initialized = False
        return cls._instance
    
    def __init__(self, db_path: str = None):
        """
        Inicializa la conexión si no ha sido inicializada previamente.
        
        Args:
            db_path: Ruta al archivo de base de datos
        """
        if self._initialized:
            return
            
        self.db_path = db_path or os.path.join(
            os.path.dirname(__file__), '..', '..', 'database', 'sgcm.db'
        )
        self.connection: Optional[sqlite3.Connection] = None
        self._initialized = True
        self.logger = logging.getLogger(__name__)
        
        # Crear directorio de base de datos si no existe
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        
        # Inicializar la base de datos
        self._init_database()
    
    def get_connection(self) -> sqlite3.Connection:
        """
        Obtiene la conexión a la base de datos.
        
        Returns:
            Conexión SQLite activa
            
        Raises:
            sqlite3.Error: Si hay problemas con la conexión
        """
        try:
            if self.connection is None:
                self.connection = sqlite3.connect(
                    self.db_path,
                    check_same_thread=False,
                    timeout=30.0
                )
                # Configurar la conexión
                self.connection.row_factory = sqlite3.Row
                self.connection.execute("PRAGMA foreign_keys = ON")
                self.connection.execute("PRAGMA journal_mode = WAL")
                
            # Verificar que la conexión esté activa
            self.connection.execute("SELECT 1")
            return self.connection
            
        except sqlite3.Error as e:
            self.logger.error(f"Error al conectar con la base de datos: {e}")
            raise
    
    def _init_database(self) -> None:
        """Inicializa las tablas de la base de datos si no existen."""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            # Crear tabla de pacientes
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS pacientes (
                    id_paciente INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre TEXT NOT NULL,
                    apellido_paterno TEXT NOT NULL,
                    apellido_materno TEXT NOT NULL,
                    email TEXT UNIQUE NOT NULL,
                    telefono TEXT NOT NULL,
                    fecha_nacimiento DATE NOT NULL,
                    direccion TEXT NOT NULL,
                    activo BOOLEAN DEFAULT 1,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Crear índices para optimizar búsquedas
            cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_pacientes_email 
                ON pacientes(email)
            ''')
            
            cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_pacientes_nombre 
                ON pacientes(nombre, apellido_paterno, apellido_materno)
            ''')
            
            cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_pacientes_activo 
                ON pacientes(activo)
            ''')
            
            # Crear trigger para actualizar updated_at automáticamente
            cursor.execute('''
                CREATE TRIGGER IF NOT EXISTS update_pacientes_timestamp 
                AFTER UPDATE ON pacientes
                BEGIN
                    UPDATE pacientes SET updated_at = CURRENT_TIMESTAMP 
                    WHERE id_paciente = NEW.id_paciente;
                END
            ''')
            
            conn.commit()
            self.logger.info("Base de datos inicializada correctamente")
            
        except sqlite3.Error as e:
            self.logger.error(f"Error al inicializar la base de datos: {e}")
            raise
    
    def execute_query(self, query: str, params: tuple = (), fetch: bool = False):
        """
        Ejecuta una consulta SQL con parámetros.
        
        Args:
            query: Consulta SQL a ejecutar
            params: Parámetros para la consulta
            fetch: Si True, retorna los resultados
            
        Returns:
            Resultados de la consulta si fetch=True, sino None
        """
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute(query, params)
            
            if fetch:
                return cursor.fetchall()
            else:
                conn.commit()
                return cursor.lastrowid
                
        except sqlite3.Error as e:
            self.logger.error(f"Error ejecutando consulta: {e}")
            conn.rollback()
            raise
    
    def close_connection(self) -> None:
        """Cierra la conexión a la base de datos."""
        if self.connection:
            try:
                self.connection.close()
                self.connection = None
                self.logger.info("Conexión a base de datos cerrada")
            except sqlite3.Error as e:
                self.logger.error(f"Error al cerrar conexión: {e}")
    
    def get_db_stats(self) -> dict:
        """
        Obtiene estadísticas básicas de la base de datos.
        
        Returns:
            Diccionario con estadísticas de la BD
        """
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            # Contar pacientes activos
            cursor.execute("SELECT COUNT(*) FROM pacientes WHERE activo = 1")
            pacientes_activos = cursor.fetchone()[0]
            
            # Contar pacientes inactivos
            cursor.execute("SELECT COUNT(*) FROM pacientes WHERE activo = 0")
            pacientes_inactivos = cursor.fetchone()[0]
            
            # Tamaño del archivo de base de datos
            db_size = os.path.getsize(self.db_path) if os.path.exists(self.db_path) else 0
            
            return {
                'pacientes_activos': pacientes_activos,
                'pacientes_inactivos': pacientes_inactivos,
                'total_pacientes': pacientes_activos + pacientes_inactivos,
                'db_size_bytes': db_size,
                'db_path': self.db_path
            }
            
        except sqlite3.Error as e:
            self.logger.error(f"Error obteniendo estadísticas: {e}")
            return {}


# Función helper para obtener la instancia del singleton
def get_db_connection() -> DatabaseConnection:
    """
    Función helper para obtener la instancia singleton de la conexión.
    
    Returns:
        Instancia única de DatabaseConnection
    """
    return DatabaseConnection()
