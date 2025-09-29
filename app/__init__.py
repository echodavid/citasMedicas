"""
Inicializador del módulo de aplicación SGCM.
Define la estructura base y exporta componentes principales.
"""

__version__ = "1.0.0"
__author__ = "SGCM Development Team - Universidad del Valle"
__description__ = "Sistema de Gestión de Citas Médicas - Módulo de Pacientes"

# Exportar componentes principales para facilitar importaciones
from .models import Paciente, BaseModel, ValidationMixin
from .services import PacienteService, BaseService
from .controllers import PacienteController, BaseController
from .utils import (
    DatabaseConnection, 
    NotificationSystem, 
    PacienteFactory,
    get_db_connection,
    get_notification_system,
    get_paciente_factory
)

__all__ = [
    # Modelos
    'Paciente',
    'BaseModel', 
    'ValidationMixin',
    
    # Servicios
    'PacienteService',
    'BaseService',
    
    # Controladores
    'PacienteController',
    'BaseController',
    
    # Utilidades y Patrones
    'DatabaseConnection',
    'NotificationSystem', 
    'PacienteFactory',
    
    # Funciones helper
    'get_db_connection',
    'get_notification_system', 
    'get_paciente_factory',
    
    # Metadatos
    '__version__',
    '__author__',
    '__description__'
]
