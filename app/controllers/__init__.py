"""
Inicializador del módulo de controladores.
Exporta todos los controladores disponibles para el manejo de peticiones HTTP.
"""

from .base_controller import BaseController
from .paciente_controller import PacienteController

__all__ = ['BaseController', 'PacienteController']
