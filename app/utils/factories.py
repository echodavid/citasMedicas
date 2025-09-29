"""
Implementación del patrón Factory Method para la creación de objetos Paciente.
Proporciona una interfaz unificada para crear instancias de pacientes.

Patrón de diseño: Factory Method
Principio SOLID: SRP - Responsabilidad única de crear objetos Paciente
"""

from typing import Dict, Any, Optional
from ..models.paciente import Paciente
from .notifications import get_notification_system
import logging


class PacienteFactory:
    """
    Factory para crear instancias de Paciente de forma controlada.
    
    Implementa el patrón Factory Method para centralizar y controlar
    la creación de objetos Paciente, aplicando validaciones y
    configuraciones específicas.
    """
    
    def __init__(self):
        self.notification_system = get_notification_system()
        self.logger = logging.getLogger(__name__)
    
    @staticmethod
    def create_paciente(data: Dict[str, Any]) -> Paciente:
        """
        Crea una nueva instancia de Paciente a partir de datos.
        
        Args:
            data: Diccionario con los datos del paciente
            
        Returns:
            Nueva instancia de Paciente
            
        Raises:
            ValueError: Si los datos no son válidos
            KeyError: Si faltan campos requeridos
        """
        try:
            # Extraer datos requeridos con valores por defecto seguros
            paciente_data = {
                'nombre': data.get('nombre', '').strip(),
                'apellido_paterno': data.get('apellido_paterno', '').strip(),
                'apellido_materno': data.get('apellido_materno', '').strip(),
                'email': data.get('email', '').strip().lower(),
                'telefono': data.get('telefono', '').strip(),
                'fecha_nacimiento': data.get('fecha_nacimiento', '').strip(),
                'direccion': data.get('direccion', '').strip(),
                'id_paciente': data.get('id_paciente')
            }
            
            # Crear instancia de paciente
            paciente = Paciente(**paciente_data)
            
            # Validar el paciente creado
            is_valid, error_message = paciente.validate()
            if not is_valid:
                raise ValueError(f"Datos de paciente inválidos: {error_message}")
            
            return paciente
            
        except KeyError as e:
            error_msg = f"Campo requerido faltante: {e}"
            logging.getLogger(__name__).error(error_msg)
            raise ValueError(error_msg)
        
        except Exception as e:
            error_msg = f"Error creando paciente: {str(e)}"
            logging.getLogger(__name__).error(error_msg)
            raise ValueError(error_msg)
    
    @staticmethod
    def create_from_form_data(form_data) -> Paciente:
        """
        Crea un paciente a partir de datos de formulario web.
        
        Args:
            form_data: Datos del formulario (Flask request.form o similar)
            
        Returns:
            Nueva instancia de Paciente
        """
        # Convertir form data a diccionario estándar
        data = {
            'nombre': form_data.get('nombre', ''),
            'apellido_paterno': form_data.get('apellido_paterno', ''),
            'apellido_materno': form_data.get('apellido_materno', ''),
            'email': form_data.get('email', ''),
            'telefono': form_data.get('telefono', ''),
            'fecha_nacimiento': form_data.get('fecha_nacimiento', ''),
            'direccion': form_data.get('direccion', ''),
        }
        
        return PacienteFactory.create_paciente(data)
    
    @staticmethod
    def create_from_database_row(row) -> Paciente:
        """
        Crea un paciente a partir de una fila de base de datos.
        
        Args:
            row: Fila de base de datos (sqlite3.Row o similar)
            
        Returns:
            Nueva instancia de Paciente
        """
        # Convertir row a diccionario
        if hasattr(row, 'keys'):
            # sqlite3.Row object
            data = dict(row)
        else:
            # Tuple o lista - asumir orden específico
            data = {
                'id_paciente': row[0],
                'nombre': row[1],
                'apellido_paterno': row[2],
                'apellido_materno': row[3],
                'email': row[4],
                'telefono': row[5],
                'fecha_nacimiento': row[6],
                'direccion': row[7],
            }
        
        return PacienteFactory.create_paciente(data)
    
    @staticmethod
    def create_empty_paciente() -> Paciente:
        """
        Crea un paciente vacío para formularios nuevos.
        
        Returns:
            Paciente con campos vacíos
        """
        empty_data = {
            'nombre': '',
            'apellido_paterno': '',
            'apellido_materno': '',
            'email': '',
            'telefono': '',
            'fecha_nacimiento': '',
            'direccion': '',
        }
        
        # Crear paciente sin validar (para formularios vacíos)
        return Paciente(**empty_data)
    
    def create_paciente_with_notification(self, data: Dict[str, Any]) -> Paciente:
        """
        Crea un paciente y envía notificación del evento.
        
        Args:
            data: Datos del paciente
            
        Returns:
            Nueva instancia de Paciente
        """
        try:
            paciente = self.create_paciente(data)
            
            # Notificar creación (sin guardar en BD aún)
            self.notification_system.notify_paciente_creado({
                'nombre_completo': paciente.get_nombre_completo(),
                'email': paciente.email,
                'id_paciente': paciente.id_paciente
            })
            
            return paciente
            
        except Exception as e:
            # Notificar error
            self.notification_system.notify_error_validacion(
                str(e), 
                {'operation': 'create_paciente', 'data': data}
            )
            raise


class PacienteBuilder:
    """
    Builder para construcción fluida de objetos Paciente.
    
    Implementa el patrón Builder para permitir la construcción
    paso a paso de objetos Paciente con validación incremental.
    """
    
    def __init__(self):
        self.reset()
    
    def reset(self) -> 'PacienteBuilder':
        """Reinicia el builder para crear un nuevo paciente."""
        self._data = {
            'nombre': '',
            'apellido_paterno': '',
            'apellido_materno': '',
            'email': '',
            'telefono': '',
            'fecha_nacimiento': '',
            'direccion': '',
        }
        return self
    
    def with_nombre(self, nombre: str) -> 'PacienteBuilder':
        """Establece el nombre del paciente."""
        self._data['nombre'] = nombre.strip() if nombre else ''
        return self
    
    def with_apellidos(self, paterno: str, materno: str) -> 'PacienteBuilder':
        """Establece los apellidos del paciente."""
        self._data['apellido_paterno'] = paterno.strip() if paterno else ''
        self._data['apellido_materno'] = materno.strip() if materno else ''
        return self
    
    def with_email(self, email: str) -> 'PacienteBuilder':
        """Establece el email del paciente."""
        self._data['email'] = email.strip().lower() if email else ''
        return self
    
    def with_telefono(self, telefono: str) -> 'PacienteBuilder':
        """Establece el teléfono del paciente."""
        self._data['telefono'] = telefono.strip() if telefono else ''
        return self
    
    def with_fecha_nacimiento(self, fecha: str) -> 'PacienteBuilder':
        """Establece la fecha de nacimiento del paciente."""
        self._data['fecha_nacimiento'] = fecha.strip() if fecha else ''
        return self
    
    def with_direccion(self, direccion: str) -> 'PacienteBuilder':
        """Establece la dirección del paciente."""
        self._data['direccion'] = direccion.strip() if direccion else ''
        return self
    
    def build(self) -> Paciente:
        """
        Construye el objeto Paciente final.
        
        Returns:
            Nueva instancia de Paciente validada
            
        Raises:
            ValueError: Si los datos no son válidos
        """
        return PacienteFactory.create_paciente(self._data.copy())


# Función helper para obtener una instancia del factory
def get_paciente_factory() -> PacienteFactory:
    """
    Obtiene una instancia del factory de pacientes.
    
    Returns:
        Nueva instancia de PacienteFactory
    """
    return PacienteFactory()


# Función helper para obtener un builder
def get_paciente_builder() -> PacienteBuilder:
    """
    Obtiene una instancia del builder de pacientes.
    
    Returns:
        Nueva instancia de PacienteBuilder
    """
    return PacienteBuilder()
