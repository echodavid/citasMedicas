"""
Controlador base para operaciones CRUD genéricas.
Define la estructura común para todos los controladores del sistema.

Principio SOLID aplicado: SRP - Responsabilidad única de definir interfaz de controladores
"""

from abc import ABC, abstractmethod
from flask import Flask, request, jsonify, render_template, flash, redirect, url_for
from typing import Any, Dict, Optional
import logging


class BaseController(ABC):
    """
    Controlador base abstracto para operaciones CRUD.
    
    Responsabilidad única: Definir la interfaz común y comportamientos
    base para todos los controladores del sistema MVC.
    """
    
    def __init__(self, app: Optional[Flask] = None):
        self.app = app
        self.logger = logging.getLogger(__name__)
        if app:
            self.register_routes(app)
    
    @abstractmethod
    def register_routes(self, app: Flask) -> None:
        """Registra las rutas del controlador en la aplicación Flask."""
        pass
    
    def _handle_success(self, message: str, redirect_endpoint: str = None, **kwargs) -> Any:
        """
        Maneja respuestas exitosas de forma consistente.
        
        Args:
            message: Mensaje de éxito a mostrar
            redirect_endpoint: Endpoint al que redirigir
            **kwargs: Argumentos adicionales para la redirección
        """
        flash(message, 'success')
        
        if request.is_json:
            return jsonify({
                'success': True,
                'message': message,
                'redirect_url': url_for(redirect_endpoint, **kwargs) if redirect_endpoint else None
            }), 200
        
        if redirect_endpoint:
            return redirect(url_for(redirect_endpoint, **kwargs))
        
        return redirect(request.referrer or '/')
    
    def _handle_error(self, error_message: str, status_code: int = 400, 
                     template: str = None, **template_kwargs) -> Any:
        """
        Maneja errores de forma consistente.
        
        Args:
            error_message: Mensaje de error
            status_code: Código de estado HTTP
            template: Template a renderizar en caso de error
            **template_kwargs: Variables para el template
        """
        flash(error_message, 'error')
        self.logger.error(f"Error en controlador: {error_message}")
        
        if request.is_json:
            return jsonify({
                'success': False,
                'error': error_message
            }), status_code
        
        if template:
            return render_template(template, error=error_message, **template_kwargs), status_code
        
        return redirect(request.referrer or '/')
    
    def _handle_validation_error(self, validation_message: str, 
                               form_data: Dict[str, Any] = None,
                               template: str = None, **template_kwargs) -> Any:
        """
        Maneja errores de validación específicamente.
        
        Args:
            validation_message: Mensaje de validación
            form_data: Datos del formulario para pre-llenar
            template: Template del formulario
            **template_kwargs: Variables adicionales para el template
        """
        flash(validation_message, 'warning')
        
        if request.is_json:
            return jsonify({
                'success': False,
                'validation_error': validation_message,
                'form_data': form_data
            }), 400
        
        if template:
            template_kwargs.update({
                'validation_error': validation_message,
                'form_data': form_data or {}
            })
            return render_template(template, **template_kwargs), 400
        
        return redirect(request.referrer or '/')
    
    def _get_form_data(self) -> Dict[str, Any]:
        """
        Extrae datos del formulario de manera segura.
        
        Returns:
            Diccionario con los datos del formulario
        """
        if request.is_json:
            return request.get_json() or {}
        else:
            return dict(request.form)
    
    def _validate_required_fields(self, data: Dict[str, Any], 
                                required_fields: list) -> Optional[str]:
        """
        Valida que todos los campos requeridos estén presentes.
        
        Args:
            data: Datos a validar
            required_fields: Lista de campos requeridos
            
        Returns:
            Mensaje de error si hay campos faltantes, None si está completo
        """
        missing_fields = []
        for field in required_fields:
            if not data.get(field, '').strip():
                missing_fields.append(field)
        
        if missing_fields:
            return f"Los siguientes campos son requeridos: {', '.join(missing_fields)}"
        
        return None
    
    def _log_action(self, action: str, details: Dict[str, Any] = None) -> None:
        """
        Registra acciones del controlador para auditoría.
        
        Args:
            action: Acción realizada
            details: Detalles adicionales de la acción
        """
        log_data = {
            'action': action,
            'user_ip': request.remote_addr,
            'user_agent': request.user_agent.string,
            'timestamp': None  # Se agrega automáticamente por el logger
        }
        
        if details:
            log_data.update(details)
        
        self.logger.info(f"Acción del controlador: {action}", extra=log_data)
