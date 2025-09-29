"""
Modelo base para la aplicación SGCM - Pacientes
Implementa el patrón Base Model con responsabilidad única de definir
la estructura común de los modelos de datos.

Principio SOLID aplicado: SRP - Una sola responsabilidad (definir estructura base)
"""

from abc import ABC, abstractmethod
from datetime import datetime
from typing import Dict, Any, Optional


class BaseModel(ABC):
    """
    Clase base abstracta para todos los modelos de datos.
    
    Responsabilidad única: Definir la interfaz común y comportamiento
    base para todos los modelos de la aplicación.
    """
    
    def __init__(self):
        self.created_at = datetime.now()
        self.updated_at = datetime.now()
    
    @abstractmethod
    def to_dict(self) -> Dict[str, Any]:
        """Convierte el modelo a diccionario para serialización"""
        pass
    
    @abstractmethod
    def validate(self) -> tuple[bool, Optional[str]]:
        """Valida los datos del modelo"""
        pass
    
    def update_timestamp(self) -> None:
        """Actualiza el timestamp de modificación"""
        self.updated_at = datetime.now()


class ValidationMixin:
    """
    Mixin para validaciones comunes de modelos.
    
    Responsabilidad única: Proporcionar métodos de validación reutilizables.
    """
    
    @staticmethod
    def validate_email(email: str) -> bool:
        """Valida formato de email básico"""
        import re
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email))
    
    @staticmethod
    def validate_phone(phone: str) -> bool:
        """Valida formato de teléfono básico"""
        import re
        # Permite números con espacios, guiones y paréntesis
        pattern = r'^[\d\s\-\(\)\+]{8,15}$'
        return bool(re.match(pattern, phone.strip()))
    
    @staticmethod
    def validate_date(date_str: str) -> bool:
        """Valida formato de fecha YYYY-MM-DD"""
        try:
            datetime.strptime(date_str, '%Y-%m-%d')
            return True
        except ValueError:
            return False
    
    @staticmethod
    def validate_required_string(value: str, min_length: int = 1) -> bool:
        """Valida que un string sea requerido y tenga longitud mínima"""
        return value and isinstance(value, str) and len(value.strip()) >= min_length
