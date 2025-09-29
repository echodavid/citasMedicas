"""
Inicializador del módulo de modelos.
Exporta todos los modelos disponibles para facilitar las importaciones.
"""

from .base_model import BaseModel, ValidationMixin
from .paciente import Paciente

__all__ = ['BaseModel', 'ValidationMixin', 'Paciente']
