"""
Inicializador del módulo de servicios.
Exporta todos los servicios disponibles para operaciones de negocio.
"""

from .base_service import BaseService
from .paciente_service import PacienteService

__all__ = ['BaseService', 'PacienteService']
