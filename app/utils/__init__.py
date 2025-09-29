"""
Inicializador del módulo de utilidades.
Exporta todas las utilidades y patrones de diseño implementados.
"""

from .database import DatabaseConnection, get_db_connection
from .notifications import (
    NotificationSystem, 
    Observer, 
    ConsoleNotificationObserver,
    LogFileObserver,
    EventType,
    get_notification_system
)
from .factories import (
    PacienteFactory,
    PacienteBuilder,
    get_paciente_factory,
    get_paciente_builder
)

__all__ = [
    'DatabaseConnection',
    'get_db_connection',
    'NotificationSystem',
    'Observer',
    'ConsoleNotificationObserver', 
    'LogFileObserver',
    'EventType',
    'get_notification_system',
    'PacienteFactory',
    'PacienteBuilder',
    'get_paciente_factory',
    'get_paciente_builder'
]
