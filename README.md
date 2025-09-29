# Sistema de Gestión de Citas Médicas - CRUD Pacientes

## Descripción
Sistema mínimo viable para gestión CRUD completa de pacientes en un Sistema de Gestión de Citas Médicas (SGCM). Implementa arquitectura MVC estricta con patrones de diseño y principios SOLID.

## Características Principales
- **Backend**: Python con Flask y SQLite
- **Frontend**: HTML, Bootstrap 5, JavaScript
- **Arquitectura**: MVC estricta
- **Patrones implementados**:
  - Singleton (conexión BD)
  - Observer (notificaciones)
  - Factory Method (creación objetos)
- **CRUD completo** para pacientes
- **Validaciones** robustas frontend/backend
- **Accesibilidad** siguiendo ISO 9241
- **Manejo de errores** profesional

## Estructura del Proyecto
```
sgcm_pacientes/
├── app/
│   ├── controllers/     # Controladores MVC
│   ├── models/         # Modelos de datos
│   ├── services/       # Lógica de negocio
│   ├── utils/          # Utilidades y patrones
│   └── views/          # Vistas (routes)
├── database/           # Base de datos SQLite
├── static/
│   ├── css/           # Estilos personalizados
│   └── js/            # JavaScript validaciones
├── templates/          # Templates HTML
├── app.py             # Punto de entrada
└── requirements.txt   # Dependencias
```

## Instalación y Ejecución

### 1. Crear entorno virtual (recomendado)
```bash
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac
```

### 2. Instalar dependencias
```bash
pip install -r requirements.txt
```

### 3. Ejecutar aplicación
```bash
python app.py
```

### 4. Acceder a la aplicación
Abrir navegador en: `http://localhost:5000`

## Funcionalidades CRUD

### Crear Paciente
- Formulario completo con validaciones
- Campos: nombre, apellidos, email, teléfono, fecha nacimiento, dirección
- Validaciones frontend y backend
- Mensajes de confirmación

### Leer Pacientes
- Lista paginada de todos los pacientes
- Vista detalle individual
- Búsqueda y filtros
- Ordenamiento por campos

### Actualizar Paciente
- Edición de datos existentes
- Pre-carga de información actual
- Validaciones de integridad
- Confirmación de cambios

### Eliminar Paciente
- Confirmación antes de eliminar
- Eliminación lógica/física
- Mensajes informativos
- Prevención accidental

## Patrones de Diseño Implementados

### 1. Singleton - DatabaseConnection
Garantiza una única instancia de conexión a la base de datos.
```python
class DatabaseConnection:
    _instance = None
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
```

### 2. Observer - NotificationSystem
Sistema de notificaciones para eventos del sistema.
```python
class NotificationObserver:
    def update(self, event_type, data):
        pass
```

### 3. Factory Method - PacienteFactory
Creación controlada de objetos Paciente.
```python
class PacienteFactory:
    @staticmethod
    def create_paciente(data):
        return Paciente(**data)
```

## Principios SOLID Aplicados

### Single Responsibility Principle (SRP)
- Cada clase tiene una responsabilidad específica
- Separación clara entre modelo, vista y controlador
- Servicios especializados para cada funcionalidad

### Open/Closed Principle (OCP)
- Extensible para nuevos tipos de pacientes
- Cerrado para modificación de funcionalidad existente

### Liskov Substitution Principle (LSP)
- Interfaces consistentes para objetos relacionados
- Polimorfismo en servicios

### Interface Segregation Principle (ISP)
- Interfaces específicas y pequeñas
- No dependencias innecesarias

### Dependency Inversion Principle (DIP)
- Dependencia de abstracciones, no concreciones
- Inyección de dependencias donde aplique

## Validaciones Implementadas

### Frontend (JavaScript)
- Validación en tiempo real
- Mensajes inmediatos al usuario
- Prevención envío formularios inválidos
- Experiencia de usuario fluida

### Backend (Python)
- Validaciones de datos estrictas
- Sanitización de entradas
- Validaciones de negocio
- Manejo robusto de errores

## Accesibilidad (ISO 9241)

### Implementado:
- Etiquetas semánticas HTML
- Atributos ARIA apropiados
- Navegación por teclado
- Contraste de colores adecuado
- Texto alternativo para elementos
- Estructura lógica de contenido
- Mensajes de error claros
- Formularios bien estructurados

## Seguridad

### Medidas implementadas:
- Validación de entrada estricta
- Escape de HTML automático (Jinja2)
- Protección CSRF básica
- Sanitización de datos
- Validación de tipos de dato

## Testing

### Para ejecutar pruebas:
```bash
python -m pytest tests/
```

## Contribución
Este es un proyecto académico. Para contribuir:
1. Fork del repositorio
2. Crear rama feature
3. Commit cambios
4. Pull request con descripción detallada

## Licencia
Proyecto académico - Universidad Veracruzana

## Autor
Desarrollado para el curso de Diseño de Software
5to Semestre - Universidad Veracruzana
