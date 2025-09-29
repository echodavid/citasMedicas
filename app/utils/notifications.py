"""
Implementación del patrón Observer para el sistema de notificaciones.
Permite notificar eventos a múltiples observadores de forma desacoplada.

Patrón de diseño: Observer
Principio SOLID: SRP - Responsabilidad única de gestionar notificaciones
"""

from abc import ABC, abstractmethod
from typing import List, Any, Dict
from datetime import datetime
import logging
from enum import Enum


class EventType(Enum):
    """Tipos de eventos del sistema."""
    PACIENTE_CREADO = "paciente_creado"
    PACIENTE_ACTUALIZADO = "paciente_actualizado"
    PACIENTE_ELIMINADO = "paciente_eliminado"
    PACIENTE_CONSULTADO = "paciente_consultado"
    ERROR_VALIDACION = "error_validacion"
    ERROR_DATABASE = "error_database"


class Observer(ABC):
    """
    Interfaz abstracta para observadores del sistema de notificaciones.
    
    Define el contrato que deben cumplir todos los observadores
    que quieran recibir notificaciones de eventos.
    """
    
    @abstractmethod
    def update(self, event_type: EventType, data: Dict[str, Any]) -> None:
        """
        Método llamado cuando ocurre un evento observado.
        
        Args:
            event_type: Tipo de evento que ocurrió
            data: Datos asociados al evento
        """
        pass


class Subject:
    """
    Clase sujeto que mantiene la lista de observadores y los notifica.
    
    Responsabilidad única: Gestionar la lista de observadores y 
    notificarlos cuando ocurren eventos relevantes.
    """
    
    def __init__(self):
        self._observers: List[Observer] = []
        self.logger = logging.getLogger(__name__)
    
    def attach(self, observer: Observer) -> None:
        """
        Agrega un observador a la lista de notificaciones.
        
        Args:
            observer: Observador a agregar
        """
        if observer not in self._observers:
            self._observers.append(observer)
            self.logger.debug(f"Observador {type(observer).__name__} agregado")
    
    def detach(self, observer: Observer) -> None:
        """
        Remueve un observador de la lista de notificaciones.
        
        Args:
            observer: Observador a remover
        """
        if observer in self._observers:
            self._observers.remove(observer)
            self.logger.debug(f"Observador {type(observer).__name__} removido")
    
    def notify(self, event_type: EventType, data: Dict[str, Any]) -> None:
        """
        Notifica a todos los observadores sobre un evento.
        
        Args:
            event_type: Tipo de evento ocurrido
            data: Datos del evento
        """
        # Manejar tanto strings como enums para event_type
        event_type_str = event_type.value if hasattr(event_type, 'value') else str(event_type)
        
        event_data = {
            'timestamp': datetime.now().isoformat(),
            'event_type': event_type_str,
            **data
        }
        
        self.logger.info(f"Notificando evento: {event_type_str}")
        
        for observer in self._observers:
            try:
                observer.update(event_type, event_data)
            except Exception as e:
                self.logger.error(f"Error notificando a {type(observer).__name__}: {e}")


class ConsoleNotificationObserver(Observer):
    """
    Observador que imprime notificaciones en la consola.
    
    Responsabilidad única: Mostrar notificaciones de eventos en la consola
    para debugging y monitoreo durante desarrollo.
    """
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def update(self, event_type: EventType, data: Dict[str, Any]) -> None:
        """Imprime la notificación en la consola."""
        timestamp = data.get('timestamp', 'N/A')
        
        if event_type == EventType.PACIENTE_CREADO:
            nombre = data.get('nombre_completo', 'Desconocido')
            print(f"[{timestamp}] ✅ Paciente creado: {nombre}")
            
        elif event_type == EventType.PACIENTE_ACTUALIZADO:
            nombre = data.get('nombre_completo', 'Desconocido')
            print(f"[{timestamp}] 🔄 Paciente actualizado: {nombre}")
            
        elif event_type == EventType.PACIENTE_ELIMINADO:
            nombre = data.get('nombre_completo', 'Desconocido')
            print(f"[{timestamp}] 🗑️ Paciente eliminado: {nombre}")
            
        elif event_type == EventType.PACIENTE_CONSULTADO:
            id_paciente = data.get('id_paciente', 'N/A')
            print(f"[{timestamp}] 👁️ Consulta paciente ID: {id_paciente}")
            
        elif event_type == EventType.ERROR_VALIDACION:
            error = data.get('error_message', 'Error desconocido')
            print(f"[{timestamp}] ❌ Error de validación: {error}")
            
        elif event_type == EventType.ERROR_DATABASE:
            error = data.get('error_message', 'Error desconocido')
            print(f"[{timestamp}] 💾 Error de base de datos: {error}")


class LogFileObserver(Observer):
    """
    Observador que registra notificaciones en archivo de log.
    
    Responsabilidad única: Persistir eventos del sistema en archivo
    para auditoría y análisis posterior.
    """
    
    def __init__(self, log_file: str = None):
        if log_file is None:
            import os
            log_dir = os.path.join(os.path.dirname(__file__), '..', '..', 'logs')
            os.makedirs(log_dir, exist_ok=True)
            log_file = os.path.join(log_dir, 'events.log')
        
        self.log_file = log_file
        self.logger = logging.getLogger(__name__)
        
        # Configurar logger específico para eventos
        self.event_logger = logging.getLogger('events')
        if not self.event_logger.handlers:
            handler = logging.FileHandler(self.log_file, encoding='utf-8')
            formatter = logging.Formatter(
                '%(asctime)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            self.event_logger.addHandler(handler)
            self.event_logger.setLevel(logging.INFO)
    
    def update(self, event_type: EventType, data: Dict[str, Any]) -> None:
        """Registra la notificación en el archivo de log."""
        try:
            # Manejar tanto strings como enums para event_type
            event_type_str = event_type.value if hasattr(event_type, 'value') else str(event_type)
            message = f"Evento: {event_type_str} - Datos: {data}"
            self.event_logger.info(message)
        except Exception as e:
            self.logger.error(f"Error escribiendo en log de eventos: {e}")


class NotificationSystem:
    """
    Sistema centralizado de notificaciones usando patrón Observer.
    
    Implementa el patrón Singleton para tener una instancia global
    del sistema de notificaciones en toda la aplicación.
    """
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(NotificationSystem, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
            
        self.subject = Subject()
        self._initialized = True
        
        # Agregar observadores por defecto
        self.add_console_observer()
        self.add_log_observer()
    
    def add_console_observer(self) -> None:
        """Agrega observador de consola."""
        console_observer = ConsoleNotificationObserver()
        self.subject.attach(console_observer)
    
    def add_log_observer(self, log_file: str = None) -> None:
        """Agrega observador de archivo de log."""
        log_observer = LogFileObserver(log_file)
        self.subject.attach(log_observer)
    
    def add_observer(self, observer: Observer) -> None:
        """Agrega un observador personalizado."""
        self.subject.attach(observer)
    
    def remove_observer(self, observer: Observer) -> None:
        """Remueve un observador."""
        self.subject.detach(observer)
    
    def notify_paciente_creado(self, paciente_data: Dict[str, Any]) -> None:
        """Notifica creación de paciente."""
        self.subject.notify(EventType.PACIENTE_CREADO, paciente_data)
    
    def notify_paciente_actualizado(self, paciente_data: Dict[str, Any]) -> None:
        """Notifica actualización de paciente."""
        self.subject.notify(EventType.PACIENTE_ACTUALIZADO, paciente_data)
    
    def notify_paciente_eliminado(self, paciente_data: Dict[str, Any]) -> None:
        """Notifica eliminación de paciente."""
        self.subject.notify(EventType.PACIENTE_ELIMINADO, paciente_data)
    
    def notify_paciente_consultado(self, paciente_id: int) -> None:
        """Notifica consulta de paciente."""
        self.subject.notify(EventType.PACIENTE_CONSULTADO, {'id_paciente': paciente_id})
    
    def notify_error_validacion(self, error_message: str, context: Dict[str, Any] = None) -> None:
        """Notifica error de validación."""
        data = {'error_message': error_message}
        if context:
            data.update(context)
        self.subject.notify(EventType.ERROR_VALIDACION, data)
    
    def notify_error_database(self, error_message: str, context: Dict[str, Any] = None) -> None:
        """Notifica error de base de datos."""
        data = {'error_message': error_message}
        if context:
            data.update(context)
        self.subject.notify(EventType.ERROR_DATABASE, data)


# Función helper para obtener el sistema de notificaciones
def get_notification_system() -> NotificationSystem:
    """
    Obtiene la instancia del sistema de notificaciones.
    
    Returns:
        Instancia singleton del sistema de notificaciones
    """
    return NotificationSystem()
