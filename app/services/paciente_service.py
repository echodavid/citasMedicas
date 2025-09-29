"""
Servicio para operaciones CRUD de Pacientes.
Implementa la lógica de negocio específica para gestión de pacientes.

Principio SOLID aplicado: SRP - Responsabilidad única de gestionar operaciones de pacientes
"""

import sqlite3
import logging
from typing import List, Optional, Dict, Any, Tuple
from .base_service import BaseService
from ..models.paciente import Paciente
from ..utils.database import get_db_connection
from ..utils.factories import PacienteFactory, get_paciente_factory
from ..utils.notifications import get_notification_system


class PacienteService(BaseService):
    """
    Servicio para operaciones CRUD de pacientes.
    
    Responsabilidad única: Gestionar todas las operaciones de negocio
    relacionadas con pacientes, incluyendo validaciones, persistencia
    y notificaciones.
    """
    
    def __init__(self):
        self.db = get_db_connection()
        self.factory = get_paciente_factory()
        self.notification_system = get_notification_system()
        self.logger = logging.getLogger(__name__)
    
    def create(self, data: Dict[str, Any]) -> Tuple[bool, Optional[int], Optional[str]]:
        """
        Crea un nuevo paciente en el sistema.
        
        Args:
            data: Datos del paciente a crear
            
        Returns:
            Tuple: (éxito, id_paciente_creado, mensaje_error)
        """
        try:
            # Crear objeto paciente usando factory
            paciente = self.factory.create_paciente(data)
            
            # Validar el paciente
            is_valid, error_message = paciente.validate()
            if not is_valid:
                self.notification_system.notify_error_validacion(
                    error_message, 
                    {'operation': 'create_paciente', 'data': data}
                )
                return False, None, error_message
            
            # Verificar email único
            exists, existing_patient, _ = self._check_email_exists(paciente.email)
            if exists:
                error_msg = f"Ya existe un paciente con el email: {paciente.email}"
                self.notification_system.notify_error_validacion(
                    error_msg,
                    {'operation': 'create_paciente', 'email': paciente.email}
                )
                return False, None, error_msg
            
            # Insertar en base de datos
            query = """
                INSERT INTO pacientes (
                    nombre, apellido_paterno, apellido_materno,
                    email, telefono, fecha_nacimiento, direccion,
                    activo, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
            """
            
            params = (
                paciente.nombre,
                paciente.apellido_paterno,
                paciente.apellido_materno,
                paciente.email,
                paciente.telefono,
                paciente.fecha_nacimiento,
                paciente.direccion,
                1  # activo
            )
            
            paciente_id = self.db.execute_query(query, params, fetch=False)
            
            if paciente_id:
                # Notificar creación exitosa
                self.notification_system.notify_paciente_creado({
                    'id_paciente': paciente_id,
                    'nombre_completo': paciente.get_nombre_completo(),
                    'email': paciente.email,
                    'edad': paciente.get_edad()
                })
                
                self.logger.info(f"Paciente creado exitosamente con ID: {paciente_id}")
                return True, paciente_id, None
            else:
                error_msg = "Error al guardar el paciente en la base de datos"
                self.notification_system.notify_error_database(error_msg)
                return False, None, error_msg
                
        except sqlite3.IntegrityError as e:
            error_msg = f"Error de integridad: {str(e)}"
            self.notification_system.notify_error_database(error_msg)
            self.logger.error(error_msg)
            return False, None, "El email ya está registrado en el sistema"
            
        except Exception as e:
            error_msg = f"Error inesperado al crear paciente: {str(e)}"
            self.notification_system.notify_error_database(error_msg)
            self.logger.error(error_msg)
            return False, None, error_msg
    
    def get_by_id(self, paciente_id: int) -> Tuple[bool, Optional[Dict[str, Any]], Optional[str]]:
        """
        Obtiene un paciente por su ID.
        
        Args:
            paciente_id: ID del paciente
            
        Returns:
            Tuple: (éxito, datos_paciente, mensaje_error)
        """
        try:
            query = """
                SELECT id_paciente, nombre, apellido_paterno, apellido_materno,
                       email, telefono, fecha_nacimiento, direccion, activo,
                       created_at, updated_at
                FROM pacientes 
                WHERE id_paciente = ? AND activo = 1
            """
            
            result = self.db.execute_query(query, (paciente_id,), fetch=True)
            
            if result:
                # Convertir resultado a paciente y luego a diccionario
                row = result[0]
                paciente = PacienteFactory.create_from_database_row(row)
                
                # Notificar consulta
                self.notification_system.notify_paciente_consultado(paciente_id)
                
                return True, paciente.to_dict(), None
            else:
                return False, None, f"No se encontró paciente con ID: {paciente_id}"
                
        except Exception as e:
            error_msg = f"Error al buscar paciente por ID {paciente_id}: {str(e)}"
            self.notification_system.notify_error_database(error_msg)
            self.logger.error(error_msg)
            return False, None, error_msg
    
    def get_all(self, active_only: bool = True) -> Tuple[bool, List[Dict[str, Any]], Optional[str]]:
        """
        Obtiene todos los pacientes del sistema.
        
        Args:
            active_only: Si solo obtener pacientes activos
            
        Returns:
            Tuple: (éxito, lista_pacientes, mensaje_error)
        """
        try:
            if active_only:
                query = """
                    SELECT id_paciente, nombre, apellido_paterno, apellido_materno,
                           email, telefono, fecha_nacimiento, direccion, activo,
                           created_at, updated_at
                    FROM pacientes 
                    WHERE activo = 1
                    ORDER BY nombre, apellido_paterno, apellido_materno
                """
                params = ()
            else:
                query = """
                    SELECT id_paciente, nombre, apellido_paterno, apellido_materno,
                           email, telefono, fecha_nacimiento, direccion, activo,
                           created_at, updated_at
                    FROM pacientes 
                    ORDER BY nombre, apellido_paterno, apellido_materno
                """
                params = ()
            
            results = self.db.execute_query(query, params, fetch=True)
            
            pacientes = []
            for row in results:
                paciente = PacienteFactory.create_from_database_row(row)
                pacientes.append(paciente.to_dict())
            
            self.logger.info(f"Obtenidos {len(pacientes)} pacientes de la base de datos")
            return True, pacientes, None
            
        except Exception as e:
            error_msg = f"Error al obtener lista de pacientes: {str(e)}"
            self.notification_system.notify_error_database(error_msg)
            self.logger.error(error_msg)
            return False, [], error_msg
    
    def update(self, paciente_id: int, data: Dict[str, Any]) -> Tuple[bool, Optional[str]]:
        """
        Actualiza los datos de un paciente existente.
        
        Args:
            paciente_id: ID del paciente a actualizar
            data: Nuevos datos del paciente
            
        Returns:
            Tuple: (éxito, mensaje_error)
        """
        try:
            # Verificar que el paciente existe
            exists, current_data, error = self.get_by_id(paciente_id)
            if not exists:
                return False, error or f"Paciente con ID {paciente_id} no encontrado"
            
            # Crear paciente con nuevos datos
            data['id_paciente'] = paciente_id
            paciente = self.factory.create_paciente(data)
            
            # Validar nuevos datos
            is_valid, error_message = paciente.validate()
            if not is_valid:
                self.notification_system.notify_error_validacion(
                    error_message,
                    {'operation': 'update_paciente', 'id_paciente': paciente_id}
                )
                return False, error_message
            
            # Verificar email único (excepto el paciente actual)
            exists, existing_patient, _ = self._check_email_exists(paciente.email, exclude_id=paciente_id)
            if exists:
                error_msg = f"Ya existe otro paciente con el email: {paciente.email}"
                self.notification_system.notify_error_validacion(
                    error_msg,
                    {'operation': 'update_paciente', 'id_paciente': paciente_id}
                )
                return False, error_msg
            
            # Actualizar en base de datos
            query = """
                UPDATE pacientes 
                SET nombre = ?, apellido_paterno = ?, apellido_materno = ?,
                    email = ?, telefono = ?, fecha_nacimiento = ?, direccion = ?
                WHERE id_paciente = ? AND activo = 1
            """
            
            params = (
                paciente.nombre,
                paciente.apellido_paterno,
                paciente.apellido_materno,
                paciente.email,
                paciente.telefono,
                paciente.fecha_nacimiento,
                paciente.direccion,
                paciente_id
            )
            
            self.db.execute_query(query, params, fetch=False)
            
            # Notificar actualización
            self.notification_system.notify_paciente_actualizado({
                'id_paciente': paciente_id,
                'nombre_completo': paciente.get_nombre_completo(),
                'email': paciente.email,
                'edad': paciente.get_edad()
            })
            
            self.logger.info(f"Paciente {paciente_id} actualizado exitosamente")
            return True, None
            
        except sqlite3.IntegrityError as e:
            error_msg = f"Error de integridad al actualizar: {str(e)}"
            self.notification_system.notify_error_database(error_msg)
            self.logger.error(error_msg)
            return False, "El email ya está registrado por otro paciente"
            
        except Exception as e:
            error_msg = f"Error al actualizar paciente {paciente_id}: {str(e)}"
            self.notification_system.notify_error_database(error_msg)
            self.logger.error(error_msg)
            return False, error_msg
    
    def delete(self, paciente_id: int, soft_delete: bool = True) -> Tuple[bool, Optional[str]]:
        """
        Elimina un paciente del sistema.
        
        Args:
            paciente_id: ID del paciente a eliminar
            soft_delete: Si hacer eliminación lógica (por defecto True)
            
        Returns:
            Tuple: (éxito, mensaje_error)
        """
        try:
            # Verificar que el paciente existe
            exists, paciente_data, error = self.get_by_id(paciente_id)
            if not exists:
                return False, error or f"Paciente con ID {paciente_id} no encontrado"
            
            if soft_delete:
                # Eliminación lógica (cambiar activo a False)
                query = "UPDATE pacientes SET activo = 0 WHERE id_paciente = ?"
                operation_type = "eliminación lógica"
            else:
                # Eliminación física (borrar registro)
                query = "DELETE FROM pacientes WHERE id_paciente = ?"
                operation_type = "eliminación física"
            
            self.db.execute_query(query, (paciente_id,), fetch=False)
            
            # Notificar eliminación
            self.notification_system.notify_paciente_eliminado({
                'id_paciente': paciente_id,
                'nombre_completo': paciente_data.get('nombre_completo', 'Desconocido'),
                'email': paciente_data.get('email', ''),
                'tipo_eliminacion': operation_type
            })
            
            self.logger.info(f"Paciente {paciente_id} eliminado ({operation_type})")
            return True, None
            
        except Exception as e:
            error_msg = f"Error al eliminar paciente {paciente_id}: {str(e)}"
            self.notification_system.notify_error_database(error_msg)
            self.logger.error(error_msg)
            return False, error_msg
    
    def search(self, criteria: Dict[str, Any]) -> Tuple[bool, List[Dict[str, Any]], Optional[str]]:
        """
        Busca pacientes según criterios específicos.
        
        Args:
            criteria: Criterios de búsqueda (nombre, email, etc.)
            
        Returns:
            Tuple: (éxito, lista_pacientes, mensaje_error)
        """
        try:
            # Construir consulta dinámica
            query_parts = ["SELECT * FROM pacientes WHERE activo = 1"]
            params = []
            
            if criteria.get('nombre'):
                query_parts.append("AND (nombre LIKE ? OR apellido_paterno LIKE ? OR apellido_materno LIKE ?)")
                search_term = f"%{criteria['nombre']}%"
                params.extend([search_term, search_term, search_term])
            
            if criteria.get('email'):
                query_parts.append("AND email LIKE ?")
                params.append(f"%{criteria['email']}%")
            
            if criteria.get('telefono'):
                query_parts.append("AND telefono LIKE ?")
                params.append(f"%{criteria['telefono']}%")
            
            query_parts.append("ORDER BY nombre, apellido_paterno, apellido_materno")
            query = " ".join(query_parts)
            
            results = self.db.execute_query(query, tuple(params), fetch=True)
            
            pacientes = []
            for row in results:
                paciente = PacienteFactory.create_from_database_row(row)
                pacientes.append(paciente.to_dict())
            
            self.logger.info(f"Búsqueda completada: {len(pacientes)} resultados")
            return True, pacientes, None
            
        except Exception as e:
            error_msg = f"Error en búsqueda de pacientes: {str(e)}"
            self.notification_system.notify_error_database(error_msg)
            self.logger.error(error_msg)
            return False, [], error_msg
    
    def _check_email_exists(self, email: str, exclude_id: Optional[int] = None) -> Tuple[bool, Optional[Dict[str, Any]], Optional[str]]:
        """
        Verifica si existe un paciente con el email dado.
        
        Args:
            email: Email a verificar
            exclude_id: ID de paciente a excluir de la búsqueda
            
        Returns:
            Tuple: (existe, datos_paciente, mensaje_error)
        """
        try:
            if exclude_id:
                query = "SELECT * FROM pacientes WHERE email = ? AND activo = 1 AND id_paciente != ?"
                params = (email, exclude_id)
            else:
                query = "SELECT * FROM pacientes WHERE email = ? AND activo = 1"
                params = (email,)
            
            result = self.db.execute_query(query, params, fetch=True)
            
            if result:
                paciente = PacienteFactory.create_from_database_row(result[0])
                return True, paciente.to_dict(), None
            else:
                return False, None, None
                
        except Exception as e:
            error_msg = f"Error verificando email {email}: {str(e)}"
            self.logger.error(error_msg)
            return False, None, error_msg
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Obtiene estadísticas de pacientes del sistema.
        
        Returns:
            Diccionario con estadísticas
        """
        try:
            stats = {}
            
            # Total de pacientes activos
            query = "SELECT COUNT(*) FROM pacientes WHERE activo = 1"
            result = self.db.execute_query(query, (), fetch=True)
            stats['total_activos'] = result[0][0] if result else 0
            
            # Total de pacientes inactivos
            query = "SELECT COUNT(*) FROM pacientes WHERE activo = 0"
            result = self.db.execute_query(query, (), fetch=True)
            stats['total_inactivos'] = result[0][0] if result else 0
            
            # Pacientes registrados hoy
            query = "SELECT COUNT(*) FROM pacientes WHERE DATE(created_at) = DATE('now') AND activo = 1"
            result = self.db.execute_query(query, (), fetch=True)
            stats['registros_hoy'] = result[0][0] if result else 0
            
            # Pacientes por rango de edad
            query = """
                SELECT 
                    COUNT(CASE WHEN (julianday('now') - julianday(fecha_nacimiento))/365 < 18 THEN 1 END) as menores,
                    COUNT(CASE WHEN (julianday('now') - julianday(fecha_nacimiento))/365 BETWEEN 18 AND 65 THEN 1 END) as adultos,
                    COUNT(CASE WHEN (julianday('now') - julianday(fecha_nacimiento))/365 > 65 THEN 1 END) as mayores
                FROM pacientes WHERE activo = 1
            """
            result = self.db.execute_query(query, (), fetch=True)
            if result:
                stats['menores_edad'] = result[0][0] or 0
                stats['adultos'] = result[0][1] or 0
                stats['adultos_mayores'] = result[0][2] or 0
            
            return stats
            
        except Exception as e:
            self.logger.error(f"Error obteniendo estadísticas: {str(e)}")
            return {}
