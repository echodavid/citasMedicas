"""
Punto de entrada principal para la aplicación SGCM - Pacientes
Sistema de Gestión de Citas Médicas - Módulo de Pacientes

Este archivo configura y ejecuta la aplicación Flask con arquitectura MVC,
implementando patrones de diseño y principios SOLID.

@author: SGCM Development Team
@version: 1.0.0
@date: 2025
"""

import os
import sys
import logging
from datetime import datetime
from flask import Flask, render_template, request
from werkzeug.exceptions import HTTPException

# Agregar el directorio de la aplicación al path de Python
app_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, app_dir)

# Importaciones de la aplicación
from app.controllers.paciente_controller import PacienteController
from app.utils.database import get_db_connection
from app.utils.notifications import get_notification_system


class SGCMApp:
    """
    Clase principal de la aplicación SGCM.
    
    Responsabilidad única: Configurar y coordinar todos los componentes
    de la aplicación Flask siguiendo el patrón de arquitectura MVC.
    """
    
    def __init__(self):
        self.app = None
        self.db_connection = None
        self.notification_system = None
        self.logger = None
        
    def create_app(self) -> Flask:
        """
        Factory method para crear y configurar la aplicación Flask.
        
        Returns:
            Flask: Instancia configurada de la aplicación
        """
        # Crear aplicación Flask
        self.app = Flask(__name__)
        
        # Configurar la aplicación
        self._configure_app()
        
        # Configurar logging
        self._setup_logging()
        
        # Inicializar componentes del sistema
        self._initialize_components()
        
        # Registrar controladores (rutas)
        self._register_controllers()
        
        # Configurar manejadores de errores
        self._setup_error_handlers()
        
        # Configurar filtros de plantillas
        self._setup_template_filters()
        
        # Configurar hooks de aplicación
        self._setup_app_hooks()
        
        return self.app
    
    def _configure_app(self) -> None:
        """Configura las variables de entorno y configuración de Flask."""
        # Configuración básica
        self.app.config.update({
            'SECRET_KEY': os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production'),
            'DEBUG': os.environ.get('FLASK_DEBUG', 'True').lower() == 'true',
            'TESTING': False,
            'WTF_CSRF_ENABLED': True,
            'WTF_CSRF_TIME_LIMIT': None,
            'MAX_CONTENT_LENGTH': 16 * 1024 * 1024,  # 16MB max file upload
            
            # Configuración de base de datos
            'DATABASE_PATH': os.path.join(app_dir, 'database', 'sgcm.db'),
            
            # Configuración de logging
            'LOG_LEVEL': os.environ.get('LOG_LEVEL', 'INFO'),
            'LOG_FILE': os.path.join(app_dir, 'logs', 'sgcm.log'),
            
            # Configuración de templates
            'TEMPLATES_AUTO_RELOAD': True,
            'EXPLAIN_TEMPLATE_LOADING': False,
            
            # Configuración de sesiones
            'SESSION_COOKIE_SECURE': os.environ.get('SESSION_SECURE', 'False').lower() == 'true',
            'SESSION_COOKIE_HTTPONLY': True,
            'SESSION_COOKIE_SAMESITE': 'Lax',
            
            # Información de la aplicación
            'APP_NAME': 'SGCM - Sistema de Gestión de Citas Médicas',
            'APP_VERSION': '1.0.0',
            'APP_DESCRIPTION': 'Módulo de Gestión de Pacientes',
            'APP_AUTHOR': 'Universidad Veracruzana - Diseño de Software'
        })
    
    def _setup_logging(self) -> None:
        """Configura el sistema de logging de la aplicación."""
        # Crear directorio de logs si no existe
        log_dir = os.path.join(app_dir, 'logs')
        os.makedirs(log_dir, exist_ok=True)
        
        # Configurar logger principal
        logging.basicConfig(
            level=getattr(logging, self.app.config['LOG_LEVEL']),
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(self.app.config['LOG_FILE'], encoding='utf-8'),
                logging.StreamHandler(sys.stdout)
            ]
        )
        
        self.logger = logging.getLogger('SGCM')
        
        # Configurar logger de Flask
        self.app.logger.setLevel(logging.INFO)
        
        # Suprimir logs excesivos de Werkzeug en desarrollo
        if self.app.config['DEBUG']:
            logging.getLogger('werkzeug').setLevel(logging.WARNING)
        
        self.logger.info("Sistema de logging configurado correctamente")
    
    def _initialize_components(self) -> None:
        """Inicializa los componentes principales del sistema."""
        try:
            # Inicializar conexión a base de datos (Singleton)
            self.db_connection = get_db_connection()
            self.logger.info("Conexión a base de datos inicializada")
            
            # Inicializar sistema de notificaciones (Observer + Singleton)
            self.notification_system = get_notification_system()
            self.logger.info("Sistema de notificaciones inicializado")
            
            # Verificar estado de la base de datos
            stats = self.db_connection.get_db_stats()
            self.logger.info(f"Estadísticas de BD: {stats}")
            
        except Exception as e:
            self.logger.error(f"Error inicializando componentes: {e}")
            raise
    
    def _register_controllers(self) -> None:
        """Registra todos los controladores de la aplicación."""
        try:
            # Registrar controlador de pacientes
            self.paciente_controller = PacienteController(self.app)
            self.logger.info("Controlador de pacientes registrado")
            
            # Ruta raíz adicional para redirección
            @self.app.route('/')
            def index():
                """Ruta principal que redirige a la lista de pacientes."""
                from flask import redirect, url_for
                return redirect(url_for('pacientes_list'))
            
            # Ruta de información del sistema
            @self.app.route('/info')
            def system_info():
                """Proporciona información del sistema para debugging."""
                if not self.app.config['DEBUG']:
                    from flask import abort
                    abort(404)
                
                return {
                    'app_name': self.app.config['APP_NAME'],
                    'version': self.app.config['APP_VERSION'],
                    'debug': self.app.config['DEBUG'],
                    'database_stats': self.db_connection.get_db_stats(),
                    'timestamp': datetime.now().isoformat()
                }
            
            self.logger.info("Rutas principales registradas")
            
        except Exception as e:
            self.logger.error(f"Error registrando controladores: {e}")
            raise
    
    def _setup_error_handlers(self) -> None:
        """Configura los manejadores de errores personalizados."""
        
        @self.app.errorhandler(404)
        def not_found_error(error):
            """Maneja errores 404 - Página no encontrada."""
            self.logger.warning(f"404 Error: {request.url}")
            return render_template('errors/404.html', 
                                 title='Página no encontrada',
                                 error_code=404,
                                 error_message='La página solicitada no existe'), 404
        
        @self.app.errorhandler(500)
        def internal_error(error):
            """Maneja errores 500 - Error interno del servidor."""
            self.logger.error(f"500 Error: {error}")
            
            # Rollback de la base de datos si hay transacción pendiente
            try:
                if self.db_connection and hasattr(self.db_connection, 'connection'):
                    if self.db_connection.connection:
                        self.db_connection.connection.rollback()
            except Exception:
                pass
            
            return render_template('errors/500.html',
                                 title='Error interno',
                                 error_code=500,
                                 error_message='Ha ocurrido un error interno'), 500
        
        @self.app.errorhandler(400)
        def bad_request_error(error):
            """Maneja errores 400 - Solicitud incorrecta."""
            self.logger.warning(f"400 Error: {error}")
            return render_template('errors/400.html',
                                 title='Solicitud incorrecta',
                                 error_code=400,
                                 error_message='La solicitud no pudo ser procesada'), 400
        
        @self.app.errorhandler(403)
        def forbidden_error(error):
            """Maneja errores 403 - Acceso prohibido."""
            self.logger.warning(f"403 Error: {error}")
            return render_template('errors/403.html',
                                 title='Acceso prohibido',
                                 error_code=403,
                                 error_message='No tiene permisos para acceder a este recurso'), 403
        
        @self.app.errorhandler(Exception)
        def handle_exception(error):
            """Maneja excepciones no controladas."""
            if isinstance(error, HTTPException):
                return error
            
            self.logger.error(f"Excepción no controlada: {error}", exc_info=True)
            
            # En producción, no mostrar detalles del error
            if not self.app.config['DEBUG']:
                return render_template('errors/500.html',
                                     title='Error del sistema',
                                     error_code=500,
                                     error_message='Ha ocurrido un error inesperado'), 500
            else:
                # En desarrollo, re-lanzar para obtener el traceback completo
                raise error
    
    def _setup_template_filters(self) -> None:
        """Configura filtros personalizados para las plantillas Jinja2."""
        
        @self.app.template_filter('highlight')
        def highlight_filter(text, search_term):
            """Resalta términos de búsqueda en el texto."""
            if not search_term or not text:
                return text
            
            import re
            pattern = re.compile(f'({re.escape(search_term)})', re.IGNORECASE)
            return pattern.sub(r'<mark class="bg-warning">\1</mark>', str(text))
        
        @self.app.template_filter('format_date')
        def format_date_filter(date_string, format_type='short'):
            """Formatea fechas para mostrar."""
            if not date_string:
                return 'N/A'
            
            try:
                if isinstance(date_string, str):
                    date_obj = datetime.fromisoformat(date_string.replace('Z', '+00:00'))
                else:
                    date_obj = date_string
                
                if format_type == 'short':
                    return date_obj.strftime('%d/%m/%Y')
                elif format_type == 'long':
                    return date_obj.strftime('%d de %B de %Y')
                elif format_type == 'datetime':
                    return date_obj.strftime('%d/%m/%Y %H:%M')
                else:
                    return date_obj.strftime('%d/%m/%Y')
            except:
                return date_string
        
        @self.app.template_filter('current_date')
        def current_date_filter(format_type='today'):
            """Obtiene la fecha actual en diferentes formatos."""
            now = datetime.now()
            if format_type == 'today':
                return now.strftime('%Y-%m-%d')
            elif format_type == 'datetime':
                return now.strftime('%Y-%m-%d %H:%M:%S')
            elif format_type == 'timestamp':
                return now.timestamp()
            else:
                return now.strftime('%Y-%m-%d')
        
        @self.app.template_filter('truncate_smart')
        def truncate_smart_filter(text, length=50, suffix='...'):
            """Trunca texto de manera inteligente, respetando palabras."""
            if not text or len(text) <= length:
                return text
            
            truncated = text[:length].rsplit(' ', 1)[0]
            return f"{truncated}{suffix}"
    
    def _setup_app_hooks(self) -> None:
        """Configura hooks y funciones que se ejecutan en diferentes momentos."""
        
        @self.app.before_request
        def before_request():
            """Se ejecuta antes de cada petición."""
            # Log de peticiones en modo debug
            if self.app.config['DEBUG']:
                self.logger.debug(f"REQUEST: {request.method} {request.url}")
            
            # Agregar información de contexto a las plantillas
            from flask import g
            g.app_name = self.app.config['APP_NAME']
            g.app_version = self.app.config['APP_VERSION']
            g.current_year = datetime.now().year
        
        @self.app.after_request
        def after_request(response):
            """Se ejecuta después de cada petición."""
            # Agregar headers de seguridad básicos
            response.headers['X-Content-Type-Options'] = 'nosniff'
            response.headers['X-Frame-Options'] = 'DENY'
            response.headers['X-XSS-Protection'] = '1; mode=block'
            
            # Log de respuestas en modo debug
            if self.app.config['DEBUG']:
                self.logger.debug(f"RESPONSE: {response.status_code} for {request.url}")
            
            return response
        
        @self.app.teardown_appcontext
        def close_db(error):
            """Cierra conexiones de base de datos al final del contexto."""
            if error:
                self.logger.error(f"Error en contexto de aplicación: {error}")
        
        @self.app.context_processor
        def inject_template_vars():
            """Inyecta variables globales en todas las plantillas."""
            return {
                'current_year': datetime.now().year,
                'app_version': self.app.config['APP_VERSION'],
                'app_name': self.app.config['APP_NAME']
            }
    
    def run(self, host='127.0.0.1', port=5000, debug=None) -> None:
        """
        Ejecuta la aplicación Flask.
        
        Args:
            host: Host donde ejecutar la aplicación
            port: Puerto donde ejecutar la aplicación  
            debug: Modo debug (None para usar configuración)
        """
        if debug is None:
            debug = self.app.config['DEBUG']
        
        self.logger.info(f"Iniciando servidor SGCM en http://{host}:{port}")
        self.logger.info(f"Modo debug: {debug}")
        
        # Notificar inicio del sistema
        if self.notification_system:
            self.notification_system.subject.notify(
                'SISTEMA_INICIADO',
                {
                    'event': 'system_startup',
                    'host': host,
                    'port': port,
                    'debug': debug,
                    'timestamp': datetime.now().isoformat()
                }
            )
        
        try:
            self.app.run(
                host=host,
                port=port,
                debug=debug,
                use_reloader=debug,
                use_debugger=debug,
                threaded=True
            )
        except Exception as e:
            self.logger.error(f"Error ejecutando aplicación: {e}")
            raise
        finally:
            # Cerrar conexiones al finalizar
            if self.db_connection:
                self.db_connection.close_connection()
            self.logger.info("Aplicación finalizada")


def main():
    """
    Función principal para ejecutar la aplicación.
    Punto de entrada cuando se ejecuta directamente el archivo.
    """
    try:
        # Crear y configurar aplicación
        sgcm_app = SGCMApp()
        app = sgcm_app.create_app()
        
        # Obtener configuración del entorno
        host = os.environ.get('FLASK_HOST', '127.0.0.1')
        port = int(os.environ.get('FLASK_PORT', 5000))
        debug = os.environ.get('FLASK_DEBUG', 'True').lower() == 'true'
        
        # Ejecutar aplicación
        sgcm_app.run(host=host, port=port, debug=debug)
        
    except KeyboardInterrupt:
        print("\n\n🛑 Aplicación interrumpida por el usuario")
    except Exception as e:
        print(f"\n❌ Error fatal ejecutando aplicación: {e}")
        import traceback
        traceback.print_exc()
    finally:
        print("\n👋 Gracias por usar SGCM - Sistema de Gestión de Citas Médicas")


if __name__ == '__main__':
    main()
