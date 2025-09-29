"""
Modelo Paciente para el SGCM
Implementa el modelo de datos para pacientes con validaciones estrictas
y cumplimiento de principios SOLID.

Principio SOLID aplicado: SRP - Responsabilidad única de representar y validar datos de paciente
"""

from datetime import datetime, date
from typing import Dict, Any, Optional
from .base_model import BaseModel, ValidationMixin


class Paciente(BaseModel, ValidationMixin):
    """
    Modelo de datos para Paciente.
    
    Responsabilidad única: Representar y validar los datos de un paciente
    en el sistema de gestión de citas médicas.
    """
    
    def __init__(self, 
                 nombre: str,
                 apellido_paterno: str,
                 apellido_materno: str,
                 email: str,
                 telefono: str,
                 fecha_nacimiento: str,  # YYYY-MM-DD
                 direccion: str,
                 id_paciente: Optional[int] = None):
        """
        Inicializa un nuevo paciente.
        
        Args:
            nombre: Nombre del paciente
            apellido_paterno: Apellido paterno
            apellido_materno: Apellido materno  
            email: Correo electrónico único
            telefono: Número de teléfono
            fecha_nacimiento: Fecha en formato YYYY-MM-DD
            direccion: Dirección completa
            id_paciente: ID único (auto-generado si es None)
        """
        super().__init__()
        self.id_paciente = id_paciente
        self.nombre = nombre.strip() if nombre else ""
        self.apellido_paterno = apellido_paterno.strip() if apellido_paterno else ""
        self.apellido_materno = apellido_materno.strip() if apellido_materno else ""
        self.email = email.strip().lower() if email else ""
        self.telefono = telefono.strip() if telefono else ""
        self.fecha_nacimiento = fecha_nacimiento
        self.direccion = direccion.strip() if direccion else ""
        self.activo = True  # Para eliminación lógica
    
    def get_nombre_completo(self) -> str:
        """Retorna el nombre completo del paciente"""
        return f"{self.nombre} {self.apellido_paterno} {self.apellido_materno}".strip()
    
    def get_edad(self) -> int:
        """Calcula y retorna la edad actual del paciente"""
        try:
            fecha_nac = datetime.strptime(self.fecha_nacimiento, '%Y-%m-%d').date()
            today = date.today()
            return today.year - fecha_nac.year - ((today.month, today.day) < (fecha_nac.month, fecha_nac.day))
        except ValueError:
            return 0
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convierte el paciente a diccionario para serialización.
        
        Returns:
            Dict con todos los datos del paciente
        """
        return {
            'id_paciente': self.id_paciente,
            'nombre': self.nombre,
            'apellido_paterno': self.apellido_paterno,
            'apellido_materno': self.apellido_materno,
            'email': self.email,
            'telefono': self.telefono,
            'fecha_nacimiento': self.fecha_nacimiento,
            'direccion': self.direccion,
            'activo': self.activo,
            'nombre_completo': self.get_nombre_completo(),
            'edad': self.get_edad(),
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    def validate(self) -> tuple[bool, Optional[str]]:
        """
        Valida todos los campos del paciente.
        
        Returns:
            Tuple: (es_valido, mensaje_error)
        """
        # Validar nombre
        if not self.validate_required_string(self.nombre, 2):
            return False, "El nombre debe tener al menos 2 caracteres"
        
        if len(self.nombre) > 50:
            return False, "El nombre no puede exceder 50 caracteres"
        
        # Validar apellido paterno
        if not self.validate_required_string(self.apellido_paterno, 2):
            return False, "El apellido paterno debe tener al menos 2 caracteres"
        
        if len(self.apellido_paterno) > 50:
            return False, "El apellido paterno no puede exceder 50 caracteres"
        
        # Validar apellido materno
        if not self.validate_required_string(self.apellido_materno, 2):
            return False, "El apellido materno debe tener al menos 2 caracteres"
        
        if len(self.apellido_materno) > 50:
            return False, "El apellido materno no puede exceder 50 caracteres"
        
        # Validar email
        if not self.email:
            return False, "El email es requerido"
        
        if not self.validate_email(self.email):
            return False, "El formato del email no es válido"
        
        if len(self.email) > 100:
            return False, "El email no puede exceder 100 caracteres"
        
        # Validar teléfono
        if not self.telefono:
            return False, "El teléfono es requerido"
        
        if not self.validate_phone(self.telefono):
            return False, "El formato del teléfono no es válido"
        
        # Validar fecha de nacimiento
        if not self.fecha_nacimiento:
            return False, "La fecha de nacimiento es requerida"
        
        if not self.validate_date(self.fecha_nacimiento):
            return False, "El formato de la fecha de nacimiento debe ser YYYY-MM-DD"
        
        # Validar que la fecha no sea futura
        try:
            fecha_nac = datetime.strptime(self.fecha_nacimiento, '%Y-%m-%d').date()
            if fecha_nac > date.today():
                return False, "La fecha de nacimiento no puede ser futura"
            
            # Validar edad mínima y máxima razonable
            edad = self.get_edad()
            if edad < 0:
                return False, "La fecha de nacimiento no es válida"
            if edad > 120:
                return False, "La edad no puede ser mayor a 120 años"
            
        except ValueError:
            return False, "La fecha de nacimiento no es válida"
        
        # Validar dirección
        if not self.validate_required_string(self.direccion, 10):
            return False, "La dirección debe tener al menos 10 caracteres"
        
        if len(self.direccion) > 200:
            return False, "La dirección no puede exceder 200 caracteres"
        
        return True, None
    
    def __str__(self) -> str:
        """Representación en string del paciente"""
        return f"Paciente(id={self.id_paciente}, nombre={self.get_nombre_completo()}, email={self.email})"
    
    def __repr__(self) -> str:
        """Representación para debugging"""
        return (f"Paciente(id_paciente={self.id_paciente}, nombre='{self.nombre}', "
               f"apellido_paterno='{self.apellido_paterno}', apellido_materno='{self.apellido_materno}', "
               f"email='{self.email}', telefono='{self.telefono}', "
               f"fecha_nacimiento='{self.fecha_nacimiento}', direccion='{self.direccion}', activo={self.activo})")
