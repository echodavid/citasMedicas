"""
Controlador para operaciones CRUD de Pacientes.
Maneja todas las peticiones HTTP relacionadas con pacientes.

Principio SOLID aplicado: SRP - Responsabilidad única de controlar peticiones de pacientes
"""

from flask import Flask, request, render_template, redirect, url_for, jsonify, flash
from typing import Any, Dict
from .base_controller import BaseController
from ..services.paciente_service import PacienteService


class PacienteController(BaseController):
    """
    Controlador para gestión de pacientes.
    
    Responsabilidad única: Manejar todas las peticiones HTTP relacionadas
    con pacientes, coordinando entre las vistas y los servicios.
    """
    
    def __init__(self, app: Flask = None):
        self.paciente_service = PacienteService()
        super().__init__(app)
    
    def register_routes(self, app: Flask) -> None:
        """Registra todas las rutas relacionadas con pacientes."""
        
        # Ruta principal - Lista de pacientes
        app.add_url_rule(
            '/', 
            'paciente_list', 
            self.list_pacientes, 
            methods=['GET']
        )
        
        app.add_url_rule(
            '/pacientes', 
            'pacientes_list', 
            self.list_pacientes, 
            methods=['GET']
        )
        
        # Crear paciente - Formulario
        app.add_url_rule(
            '/pacientes/nuevo', 
            'paciente_new', 
            self.new_paciente, 
            methods=['GET']
        )
        
        # Crear paciente - Procesar
        app.add_url_rule(
            '/pacientes/crear', 
            'paciente_create', 
            self.create_paciente, 
            methods=['POST']
        )
        
        # Ver detalle de paciente
        app.add_url_rule(
            '/pacientes/<int:paciente_id>', 
            'paciente_detail', 
            self.detail_paciente, 
            methods=['GET']
        )
        
        # Editar paciente - Formulario
        app.add_url_rule(
            '/pacientes/<int:paciente_id>/editar', 
            'paciente_edit', 
            self.edit_paciente, 
            methods=['GET']
        )
        
        # Actualizar paciente - Procesar
        app.add_url_rule(
            '/pacientes/<int:paciente_id>/actualizar', 
            'paciente_update', 
            self.update_paciente, 
            methods=['POST']
        )
        
        # Eliminar paciente
        app.add_url_rule(
            '/pacientes/<int:paciente_id>/eliminar', 
            'paciente_delete', 
            self.delete_paciente, 
            methods=['POST', 'DELETE']
        )
        
        # Búsqueda de pacientes
        app.add_url_rule(
            '/pacientes/buscar', 
            'paciente_search', 
            self.search_pacientes, 
            methods=['GET', 'POST']
        )
        
        # API endpoints para AJAX
        app.add_url_rule(
            '/api/pacientes', 
            'api_pacientes_list', 
            self.api_list_pacientes, 
            methods=['GET']
        )
        
        app.add_url_rule(
            '/api/pacientes/<int:paciente_id>', 
            'api_paciente_detail', 
            self.api_detail_paciente, 
            methods=['GET']
        )
    
    def list_pacientes(self) -> Any:
        """
        Muestra la lista de todos los pacientes activos.
        
        Returns:
            Template renderizado con la lista de pacientes
        """
        try:
            self._log_action('list_pacientes_view')
            
            success, pacientes, error = self.paciente_service.get_all()
            
            if not success:
                return self._handle_error(
                    f"Error al obtener pacientes: {error}",
                    template='pacientes/list.html',
                    pacientes=[]
                )
            
            # Obtener estadísticas para el dashboard
            stats = self.paciente_service.get_statistics()
            
            return render_template(
                'pacientes/list.html',
                pacientes=pacientes,
                stats=stats,
                title='Lista de Pacientes'
            )
            
        except Exception as e:
            return self._handle_error(
                f"Error inesperado: {str(e)}",
                template='pacientes/list.html',
                pacientes=[]
            )
    
    def new_paciente(self) -> Any:
        """
        Muestra el formulario para crear un nuevo paciente.
        
        Returns:
            Template del formulario de creación
        """
        self._log_action('new_paciente_form_view')
        
        return render_template(
            'pacientes/form.html',
            title='Nuevo Paciente',
            form_action=url_for('paciente_create'),
            is_edit=False,
            paciente={}  # Formulario vacío
        )
    
    def create_paciente(self) -> Any:
        """
        Procesa la creación de un nuevo paciente.
        
        Returns:
            Redirección o template con errores
        """
        try:
            form_data = self._get_form_data()
            
            # Validar campos requeridos
            required_fields = [
                'nombre', 'apellido_paterno', 'apellido_materno',
                'email', 'telefono', 'fecha_nacimiento', 'direccion'
            ]
            
            validation_error = self._validate_required_fields(form_data, required_fields)
            if validation_error:
                return self._handle_validation_error(
                    validation_error,
                    form_data=form_data,
                    template='pacientes/form.html',
                    title='Nuevo Paciente',
                    form_action=url_for('paciente_create'),
                    is_edit=False,
                    paciente=form_data
                )
            
            # Crear paciente usando el servicio
            success, paciente_id, error = self.paciente_service.create(form_data)
            
            if success:
                self._log_action('paciente_created', {'paciente_id': paciente_id})
                return self._handle_success(
                    f"Paciente creado exitosamente con ID: {paciente_id}",
                    redirect_endpoint='paciente_detail',
                    paciente_id=paciente_id
                )
            else:
                return self._handle_validation_error(
                    error,
                    form_data=form_data,
                    template='pacientes/form.html',
                    title='Nuevo Paciente',
                    form_action=url_for('paciente_create'),
                    is_edit=False,
                    paciente=form_data
                )
                
        except Exception as e:
            return self._handle_error(
                f"Error procesando creación: {str(e)}",
                template='pacientes/form.html',
                title='Nuevo Paciente',
                form_action=url_for('paciente_create'),
                is_edit=False,
                paciente=form_data
            )
    
    def detail_paciente(self, paciente_id: int) -> Any:
        """
        Muestra los detalles de un paciente específico.
        
        Args:
            paciente_id: ID del paciente a mostrar
            
        Returns:
            Template con los detalles del paciente
        """
        try:
            self._log_action('detail_paciente_view', {'paciente_id': paciente_id})
            
            success, paciente, error = self.paciente_service.get_by_id(paciente_id)
            
            if not success:
                return self._handle_error(
                    error or f"Paciente {paciente_id} no encontrado",
                    status_code=404,
                    template='errors/404.html'
                )
            
            return render_template(
                'pacientes/detail.html',
                paciente=paciente,
                title=f"Paciente: {paciente.get('nombre_completo', 'N/A')}"
            )
            
        except Exception as e:
            return self._handle_error(
                f"Error obteniendo paciente {paciente_id}: {str(e)}",
                status_code=500,
                template='errors/500.html'
            )
    
    def edit_paciente(self, paciente_id: int) -> Any:
        """
        Muestra el formulario para editar un paciente existente.
        
        Args:
            paciente_id: ID del paciente a editar
            
        Returns:
            Template del formulario de edición
        """
        try:
            self._log_action('edit_paciente_form_view', {'paciente_id': paciente_id})
            
            success, paciente, error = self.paciente_service.get_by_id(paciente_id)
            
            if not success:
                return self._handle_error(
                    error or f"Paciente {paciente_id} no encontrado",
                    status_code=404
                )
            
            return render_template(
                'pacientes/form.html',
                title=f"Editar: {paciente.get('nombre_completo', 'Paciente')}",
                form_action=url_for('paciente_update', paciente_id=paciente_id),
                is_edit=True,
                paciente=paciente
            )
            
        except Exception as e:
            return self._handle_error(
                f"Error cargando formulario de edición: {str(e)}"
            )
    
    def update_paciente(self, paciente_id: int) -> Any:
        """
        Procesa la actualización de un paciente existente.
        
        Args:
            paciente_id: ID del paciente a actualizar
            
        Returns:
            Redirección o template con errores
        """
        try:
            form_data = self._get_form_data()
            
            # Validar campos requeridos
            required_fields = [
                'nombre', 'apellido_paterno', 'apellido_materno',
                'email', 'telefono', 'fecha_nacimiento', 'direccion'
            ]
            
            validation_error = self._validate_required_fields(form_data, required_fields)
            if validation_error:
                return self._handle_validation_error(
                    validation_error,
                    form_data=form_data,
                    template='pacientes/form.html',
                    title=f"Editar Paciente {paciente_id}",
                    form_action=url_for('paciente_update', paciente_id=paciente_id),
                    is_edit=True,
                    paciente=form_data
                )
            
            # Actualizar paciente usando el servicio
            success, error = self.paciente_service.update(paciente_id, form_data)
            
            if success:
                self._log_action('paciente_updated', {'paciente_id': paciente_id})
                return self._handle_success(
                    "Paciente actualizado exitosamente",
                    redirect_endpoint='paciente_detail',
                    paciente_id=paciente_id
                )
            else:
                return self._handle_validation_error(
                    error,
                    form_data=form_data,
                    template='pacientes/form.html',
                    title=f"Editar Paciente {paciente_id}",
                    form_action=url_for('paciente_update', paciente_id=paciente_id),
                    is_edit=True,
                    paciente=form_data
                )
                
        except Exception as e:
            return self._handle_error(
                f"Error procesando actualización: {str(e)}"
            )
    
    def delete_paciente(self, paciente_id: int) -> Any:
        """
        Elimina un paciente (eliminación lógica por defecto).
        
        Args:
            paciente_id: ID del paciente a eliminar
            
        Returns:
            Redirección con mensaje de confirmación
        """
        try:
            # Verificar si es eliminación física (solo para administradores en producción)
            force_delete = request.form.get('force_delete') == 'true'
            
            success, error = self.paciente_service.delete(
                paciente_id, 
                soft_delete=not force_delete
            )
            
            if success:
                delete_type = "físicamente" if force_delete else "lógicamente"
                self._log_action(
                    'paciente_deleted', 
                    {'paciente_id': paciente_id, 'force_delete': force_delete}
                )
                return self._handle_success(
                    f"Paciente eliminado {delete_type}",
                    redirect_endpoint='pacientes_list'
                )
            else:
                return self._handle_error(error)
                
        except Exception as e:
            return self._handle_error(
                f"Error eliminando paciente: {str(e)}"
            )
    
    def search_pacientes(self) -> Any:
        """
        Busca pacientes según criterios específicos.
        
        Returns:
            Template con resultados de búsqueda
        """
        try:
            search_criteria = {}
            
            if request.method == 'POST':
                form_data = self._get_form_data()
                search_criteria = {
                    'nombre': form_data.get('nombre', '').strip(),
                    'email': form_data.get('email', '').strip(),
                    'telefono': form_data.get('telefono', '').strip()
                }
                # Remover criterios vacíos
                search_criteria = {k: v for k, v in search_criteria.items() if v}
            else:
                # GET request con parámetros de consulta
                search_criteria = {
                    'nombre': request.args.get('nombre', '').strip(),
                    'email': request.args.get('email', '').strip(),
                    'telefono': request.args.get('telefono', '').strip()
                }
                search_criteria = {k: v for k, v in search_criteria.items() if v}
            
            if search_criteria:
                success, pacientes, error = self.paciente_service.search(search_criteria)
                
                if not success:
                    return self._handle_error(
                        f"Error en búsqueda: {error}",
                        template='pacientes/search.html',
                        search_criteria=search_criteria,
                        pacientes=[]
                    )
                
                self._log_action('paciente_search', {'criteria': search_criteria})
            else:
                pacientes = []
            
            return render_template(
                'pacientes/search.html',
                title='Buscar Pacientes',
                search_criteria=search_criteria,
                pacientes=pacientes,
                has_searched=bool(search_criteria)
            )
            
        except Exception as e:
            return self._handle_error(
                f"Error en búsqueda: {str(e)}",
                template='pacientes/search.html',
                search_criteria={},
                pacientes=[]
            )
    
    # API Endpoints para AJAX
    
    def api_list_pacientes(self) -> Any:
        """API endpoint para obtener lista de pacientes en JSON."""
        try:
            success, pacientes, error = self.paciente_service.get_all()
            
            if success:
                return jsonify({
                    'success': True,
                    'data': pacientes,
                    'count': len(pacientes)
                })
            else:
                return jsonify({
                    'success': False,
                    'error': error
                }), 400
                
        except Exception as e:
            return jsonify({
                'success': False,
                'error': str(e)
            }), 500
    
    def api_detail_paciente(self, paciente_id: int) -> Any:
        """API endpoint para obtener detalles de un paciente en JSON."""
        try:
            success, paciente, error = self.paciente_service.get_by_id(paciente_id)
            
            if success:
                return jsonify({
                    'success': True,
                    'data': paciente
                })
            else:
                return jsonify({
                    'success': False,
                    'error': error
                }), 404
                
        except Exception as e:
            return jsonify({
                'success': False,
                'error': str(e)
            }), 500
