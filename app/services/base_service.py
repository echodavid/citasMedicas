"""
Servicio base para operaciones CRUD genéricas.
Implementa la interfaz común para todos los servicios de datos.

Principio SOLID aplicado: SRP - Responsabilidad única de definir operaciones CRUD
"""

from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Any, Tuple


class BaseService(ABC):
    """
    Servicio base abstracto que define las operaciones CRUD estándar.
    
    Responsabilidad única: Definir la interfaz común para todos
    los servicios de datos del sistema.
    """
    
    @abstractmethod
    def create(self, data: Dict[str, Any]) -> Tuple[bool, Optional[int], Optional[str]]:
        """
        Crea un nuevo registro.
        
        Args:
            data: Datos del registro a crear
            
        Returns:
            Tuple: (éxito, id_creado, mensaje_error)
        """
        pass
    
    @abstractmethod
    def get_by_id(self, record_id: int) -> Tuple[bool, Optional[Dict[str, Any]], Optional[str]]:
        """
        Obtiene un registro por su ID.
        
        Args:
            record_id: ID del registro
            
        Returns:
            Tuple: (éxito, datos, mensaje_error)
        """
        pass
    
    @abstractmethod
    def get_all(self, active_only: bool = True) -> Tuple[bool, List[Dict[str, Any]], Optional[str]]:
        """
        Obtiene todos los registros.
        
        Args:
            active_only: Si solo obtener registros activos
            
        Returns:
            Tuple: (éxito, lista_registros, mensaje_error)
        """
        pass
    
    @abstractmethod
    def update(self, record_id: int, data: Dict[str, Any]) -> Tuple[bool, Optional[str]]:
        """
        Actualiza un registro existente.
        
        Args:
            record_id: ID del registro a actualizar
            data: Nuevos datos
            
        Returns:
            Tuple: (éxito, mensaje_error)
        """
        pass
    
    @abstractmethod
    def delete(self, record_id: int, soft_delete: bool = True) -> Tuple[bool, Optional[str]]:
        """
        Elimina un registro.
        
        Args:
            record_id: ID del registro a eliminar
            soft_delete: Si hacer eliminación lógica
            
        Returns:
            Tuple: (éxito, mensaje_error)
        """
        pass
    
    @abstractmethod
    def search(self, criteria: Dict[str, Any]) -> Tuple[bool, List[Dict[str, Any]], Optional[str]]:
        """
        Busca registros según criterios.
        
        Args:
            criteria: Criterios de búsqueda
            
        Returns:
            Tuple: (éxito, lista_registros, mensaje_error)
        """
        pass
