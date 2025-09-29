/**
 * SGCM - Pacientes - JavaScript Principal
 * Sistema de Gestión de Citas Médicas
 * 
 * Funcionalidades principales de JavaScript para mejorar la experiencia
 * de usuario, accesibilidad y validaciones del lado del cliente.
 * 
 * @version 1.0.0
 * @author SGCM Development Team
 */

/* ============================================
   CONFIGURACIÓN GLOBAL Y CONSTANTES
   ============================================ */

const SGCM = {
    // Configuración general
    config: {
        animationDuration: 300,
        autoHideAlerts: 10000,
        debounceDelay: 300,
        maxRetries: 3
    },
    
    // URLs de la API (se pueden configurar desde el servidor)
    api: {
        base: '/api',
        pacientes: '/api/pacientes'
    },
    
    // Estado de la aplicación
    state: {
        isLoading: false,
        currentView: 'table',
        validationErrors: {},
        formData: {}
    },
    
    // Utilidades
    utils: {},
    
    // Validadores
    validators: {},
    
    // Componentes UI
    ui: {},
    
    // Inicializadores
    init: {}
};

/* ============================================
   UTILIDADES GENERALES
   ============================================ */

SGCM.utils = {
    /**
     * Debounce function para optimizar eventos
     * @param {Function} func - Función a ejecutar
     * @param {number} delay - Retraso en ms
     * @returns {Function}
     */
    debounce: function(func, delay = SGCM.config.debounceDelay) {
        let timeoutId;
        return function (...args) {
            clearTimeout(timeoutId);
            timeoutId = setTimeout(() => func.apply(this, args), delay);
        };
    },

    /**
     * Throttle function para limitar ejecuciones
     * @param {Function} func - Función a ejecutar
     * @param {number} delay - Retraso en ms
     * @returns {Function}
     */
    throttle: function(func, delay = SGCM.config.debounceDelay) {
        let timeoutId;
        let lastExecTime = 0;
        return function (...args) {
            const currentTime = Date.now();
            if (currentTime - lastExecTime > delay) {
                func.apply(this, args);
                lastExecTime = currentTime;
            } else {
                clearTimeout(timeoutId);
                timeoutId = setTimeout(() => {
                    func.apply(this, args);
                    lastExecTime = Date.now();
                }, delay - (currentTime - lastExecTime));
            }
        };
    },

    /**
     * Sanitiza texto para prevenir XSS
     * @param {string} text - Texto a sanitizar
     * @returns {string}
     */
    sanitizeText: function(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    },

    /**
     * Formatea números de teléfono
     * @param {string} phone - Número a formatear
     * @returns {string}
     */
    formatPhone: function(phone) {
        const cleaned = phone.replace(/\D/g, '');
        if (cleaned.length === 10) {
            return cleaned.replace(/(\d{3})(\d{3})(\d{4})/, '($1) $2-$3');
        }
        return phone;
    },

    /**
     * Valida formato de email
     * @param {string} email - Email a validar
     * @returns {boolean}
     */
    isValidEmail: function(email) {
        const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        return emailRegex.test(email);
    },

    /**
     * Capitaliza la primera letra de cada palabra
     * @param {string} text - Texto a capitalizar
     * @returns {string}
     */
    capitalize: function(text) {
        return text.replace(/\b\w/g, l => l.toUpperCase());
    },

    /**
     * Copia texto al portapapeles
     * @param {string} text - Texto a copiar
     * @returns {Promise<boolean>}
     */
    copyToClipboard: async function(text) {
        try {
            if (navigator.clipboard && navigator.clipboard.writeText) {
                await navigator.clipboard.writeText(text);
                return true;
            } else {
                // Fallback para navegadores más antiguos
                const textArea = document.createElement('textarea');
                textArea.value = text;
                textArea.style.position = 'fixed';
                textArea.style.left = '-999999px';
                textArea.style.top = '-999999px';
                document.body.appendChild(textArea);
                textArea.focus();
                textArea.select();
                const result = document.execCommand('copy');
                document.body.removeChild(textArea);
                return result;
            }
        } catch (err) {
            console.error('Error al copiar al portapapeles:', err);
            return false;
        }
    },

    /**
     * Genera ID único
     * @returns {string}
     */
    generateId: function() {
        return 'sgcm_' + Math.random().toString(36).substr(2, 9);
    },

    /**
     * Formatea fecha para mostrar
     * @param {string|Date} date - Fecha a formatear
     * @returns {string}
     */
    formatDate: function(date) {
        try {
            const d = new Date(date);
            return d.toLocaleDateString('es-ES', {
                year: 'numeric',
                month: 'long',
                day: 'numeric'
            });
        } catch (err) {
            return date;
        }
    }
};

/* ============================================
   VALIDADORES
   ============================================ */

SGCM.validators = {
    /**
     * Valida campo requerido
     * @param {string} value - Valor a validar
     * @param {number} minLength - Longitud mínima
     * @returns {Object}
     */
    required: function(value, minLength = 1) {
        const isValid = value && value.trim().length >= minLength;
        return {
            isValid,
            message: isValid ? '' : `Este campo es requerido${minLength > 1 ? ` (mínimo ${minLength} caracteres)` : ''}`
        };
    },

    /**
     * Valida email
     * @param {string} email - Email a validar
     * @returns {Object}
     */
    email: function(email) {
        if (!email) {
            return { isValid: false, message: 'El email es requerido' };
        }
        
        const isValid = SGCM.utils.isValidEmail(email);
        return {
            isValid,
            message: isValid ? '' : 'Ingrese un formato de email válido'
        };
    },

    /**
     * Valida teléfono
     * @param {string} phone - Teléfono a validar
     * @returns {Object}
     */
    phone: function(phone) {
        if (!phone) {
            return { isValid: false, message: 'El teléfono es requerido' };
        }
        
        const phoneRegex = /^[\d\s\-\(\)\+]{8,15}$/;
        const isValid = phoneRegex.test(phone.trim());
        return {
            isValid,
            message: isValid ? '' : 'Ingrese un número de teléfono válido (8-15 dígitos)'
        };
    },

    /**
     * Valida fecha de nacimiento
     * @param {string} date - Fecha a validar
     * @returns {Object}
     */
    birthDate: function(date) {
        if (!date) {
            return { isValid: false, message: 'La fecha de nacimiento es requerida' };
        }
        
        const birthDate = new Date(date);
        const today = new Date();
        const age = today.getFullYear() - birthDate.getFullYear();
        
        if (birthDate > today) {
            return { isValid: false, message: 'La fecha de nacimiento no puede ser futura' };
        }
        
        if (age > 120) {
            return { isValid: false, message: 'Edad no válida (mayor a 120 años)' };
        }
        
        return { isValid: true, message: '' };
    },

    /**
     * Valida longitud de texto
     * @param {string} text - Texto a validar
     * @param {number} min - Longitud mínima
     * @param {number} max - Longitud máxima
     * @returns {Object}
     */
    length: function(text, min = 0, max = Infinity) {
        const length = text ? text.trim().length : 0;
        const isValid = length >= min && length <= max;
        
        let message = '';
        if (length < min) {
            message = `Debe tener al menos ${min} caracteres`;
        } else if (length > max) {
            message = `No puede exceder ${max} caracteres`;
        }
        
        return { isValid, message };
    }
};

/* ============================================
   COMPONENTES DE INTERFAZ DE USUARIO
   ============================================ */

SGCM.ui = {
    /**
     * Muestra notificación temporal
     * @param {string} message - Mensaje a mostrar
     * @param {string} type - Tipo de alerta (success, error, warning, info)
     * @param {number} duration - Duración en ms
     */
    showNotification: function(message, type = 'info', duration = SGCM.config.autoHideAlerts) {
        const alertClass = {
            'success': 'alert-success',
            'error': 'alert-danger',
            'warning': 'alert-warning',
            'info': 'alert-info'
        }[type] || 'alert-info';
        
        const iconClass = {
            'success': 'bi-check-circle',
            'error': 'bi-exclamation-triangle',
            'warning': 'bi-exclamation-circle',
            'info': 'bi-info-circle'
        }[type] || 'bi-info-circle';
        
        const alertId = SGCM.utils.generateId();
        const alertHtml = `
            <div id="${alertId}" class="alert ${alertClass} alert-dismissible fade show position-fixed" 
                 style="top: 20px; right: 20px; z-index: 9999; min-width: 350px; max-width: 500px;" 
                 role="alert" aria-live="polite">
                <i class="bi ${iconClass} me-2" aria-hidden="true"></i>
                <strong>${type.charAt(0).toUpperCase() + type.slice(1)}:</strong> ${SGCM.utils.sanitizeText(message)}
                <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Cerrar notificación"></button>
            </div>
        `;
        
        document.body.insertAdjacentHTML('beforeend', alertHtml);
        
        // Auto-ocultar después del tiempo especificado
        if (duration > 0) {
            setTimeout(() => {
                const alert = document.getElementById(alertId);
                if (alert && alert.parentNode) {
                    alert.remove();
                }
            }, duration);
        }
    },

    /**
     * Muestra/oculta indicador de carga en botón
     * @param {HTMLElement} button - Botón a modificar
     * @param {boolean} loading - Estado de carga
     * @param {string} loadingText - Texto durante la carga
     */
    toggleButtonLoading: function(button, loading, loadingText = 'Procesando...') {
        if (!button) return;
        
        if (loading) {
            button.disabled = true;
            button.dataset.originalText = button.innerHTML;
            button.innerHTML = `
                <span class="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span>
                ${loadingText}
            `;
            button.classList.add('loading');
        } else {
            button.disabled = false;
            button.innerHTML = button.dataset.originalText || button.innerHTML;
            button.classList.remove('loading');
        }
    },

    /**
     * Muestra modal de confirmación
     * @param {string} title - Título del modal
     * @param {string} message - Mensaje del modal
     * @param {Function} onConfirm - Callback de confirmación
     * @param {Function} onCancel - Callback de cancelación
     */
    showConfirmDialog: function(title, message, onConfirm, onCancel = null) {
        const modalId = SGCM.utils.generateId();
        const modalHtml = `
            <div class="modal fade" id="${modalId}" tabindex="-1" aria-labelledby="${modalId}Label" aria-hidden="true">
                <div class="modal-dialog modal-dialog-centered">
                    <div class="modal-content">
                        <div class="modal-header">
                            <h5 class="modal-title" id="${modalId}Label">
                                <i class="bi bi-question-circle me-2" aria-hidden="true"></i>
                                ${SGCM.utils.sanitizeText(title)}
                            </h5>
                            <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Cerrar"></button>
                        </div>
                        <div class="modal-body">
                            <p>${SGCM.utils.sanitizeText(message)}</p>
                        </div>
                        <div class="modal-footer">
                            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal" id="${modalId}Cancel">
                                <i class="bi bi-x-circle me-1" aria-hidden="true"></i>
                                Cancelar
                            </button>
                            <button type="button" class="btn btn-primary" id="${modalId}Confirm">
                                <i class="bi bi-check-circle me-1" aria-hidden="true"></i>
                                Confirmar
                            </button>
                        </div>
                    </div>
                </div>
            </div>
        `;
        
        document.body.insertAdjacentHTML('beforeend', modalHtml);
        
        const modal = document.getElementById(modalId);
        const bsModal = new bootstrap.Modal(modal);
        
        // Event handlers
        document.getElementById(`${modalId}Confirm`).addEventListener('click', function() {
            bsModal.hide();
            if (onConfirm) onConfirm();
        });
        
        document.getElementById(`${modalId}Cancel`).addEventListener('click', function() {
            if (onCancel) onCancel();
        });
        
        // Limpiar modal después de cerrar
        modal.addEventListener('hidden.bs.modal', function() {
            modal.remove();
        });
        
        bsModal.show();
    },

    /**
     * Resalta texto coincidente en búsquedas
     * @param {string} text - Texto original
     * @param {string} search - Término a resaltar
     * @returns {string}
     */
    highlightSearchTerm: function(text, search) {
        if (!search || !text) return text;
        
        const regex = new RegExp(`(${search.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')})`, 'gi');
        return text.replace(regex, '<mark class="bg-warning">$1</mark>');
    },

    /**
     * Anima elemento con fade in
     * @param {HTMLElement} element - Elemento a animar
     */
    fadeIn: function(element) {
        if (!element) return;
        
        element.style.opacity = '0';
        element.style.transform = 'translateY(20px)';
        element.style.transition = `all ${SGCM.config.animationDuration}ms ease-out`;
        
        requestAnimationFrame(() => {
            element.style.opacity = '1';
            element.style.transform = 'translateY(0)';
        });
    },

    /**
     * Scrolls suave hacia elemento
     * @param {HTMLElement|string} target - Elemento o selector
     * @param {number} offset - Offset en pixels
     */
    smoothScrollTo: function(target, offset = 0) {
        const element = typeof target === 'string' ? document.querySelector(target) : target;
        if (!element) return;
        
        const targetPosition = element.offsetTop - offset;
        window.scrollTo({
            top: targetPosition,
            behavior: 'smooth'
        });
    }
};

/* ============================================
   VALIDACIÓN DE FORMULARIOS
   ============================================ */

SGCM.form = {
    /**
     * Valida campo individual
     * @param {HTMLElement} field - Campo a validar
     * @param {Object} rules - Reglas de validación
     * @returns {boolean}
     */
    validateField: function(field, rules = {}) {
        if (!field) return false;
        
        const value = field.value.trim();
        const fieldName = field.name || field.id;
        let isValid = true;
        let errorMessage = '';
        
        // Validación requerida
        if (rules.required) {
            const result = SGCM.validators.required(value, rules.minLength || 1);
            if (!result.isValid) {
                isValid = false;
                errorMessage = result.message;
            }
        }
        
        // Validación de email
        if (isValid && field.type === 'email' && value) {
            const result = SGCM.validators.email(value);
            if (!result.isValid) {
                isValid = false;
                errorMessage = result.message;
            }
        }
        
        // Validación de teléfono
        if (isValid && field.type === 'tel' && value) {
            const result = SGCM.validators.phone(value);
            if (!result.isValid) {
                isValid = false;
                errorMessage = result.message;
            }
        }
        
        // Validación de fecha de nacimiento
        if (isValid && field.name === 'fecha_nacimiento' && value) {
            const result = SGCM.validators.birthDate(value);
            if (!result.isValid) {
                isValid = false;
                errorMessage = result.message;
            }
        }
        
        // Validación de longitud
        if (isValid && (rules.minLength || rules.maxLength)) {
            const result = SGCM.validators.length(value, rules.minLength, rules.maxLength);
            if (!result.isValid) {
                isValid = false;
                errorMessage = result.message;
            }
        }
        
        // Aplicar estilos de validación
        this.setFieldValidation(field, isValid, errorMessage);
        
        return isValid;
    },

    /**
     * Establece estado visual de validación
     * @param {HTMLElement} field - Campo a modificar
     * @param {boolean} isValid - Estado de validación
     * @param {string} errorMessage - Mensaje de error
     */
    setFieldValidation: function(field, isValid, errorMessage = '') {
        field.classList.remove('is-valid', 'is-invalid');
        
        if (isValid) {
            field.classList.add('is-valid');
        } else {
            field.classList.add('is-invalid');
        }
        
        // Actualizar mensaje de error
        const feedbackElement = field.parentElement.querySelector('.invalid-feedback');
        if (feedbackElement) {
            feedbackElement.textContent = errorMessage;
        }
        
        // Actualizar estado en objeto global
        const fieldName = field.name || field.id;
        if (fieldName) {
            if (isValid) {
                delete SGCM.state.validationErrors[fieldName];
            } else {
                SGCM.state.validationErrors[fieldName] = errorMessage;
            }
        }
    },

    /**
     * Valida formulario completo
     * @param {HTMLFormElement} form - Formulario a validar
     * @returns {boolean}
     */
    validateForm: function(form) {
        if (!form) return false;
        
        const fields = form.querySelectorAll('input, textarea, select');
        let isFormValid = true;
        const errors = [];
        
        fields.forEach(field => {
            const rules = {
                required: field.hasAttribute('required'),
                minLength: field.getAttribute('minlength'),
                maxLength: field.getAttribute('maxlength')
            };
            
            const isFieldValid = this.validateField(field, rules);
            if (!isFieldValid) {
                isFormValid = false;
                errors.push({
                    field: field.name || field.id,
                    message: SGCM.state.validationErrors[field.name || field.id] || 'Campo inválido'
                });
            }
        });
        
        // Mostrar resumen de errores si hay
        if (!isFormValid) {
            this.showValidationSummary(errors);
            
            // Enfocar primer campo con error
            const firstInvalidField = form.querySelector('.is-invalid');
            if (firstInvalidField) {
                firstInvalidField.focus();
                SGCM.ui.smoothScrollTo(firstInvalidField, 100);
            }
        } else {
            this.hideValidationSummary();
        }
        
        return isFormValid;
    },

    /**
     * Muestra resumen de errores de validación
     * @param {Array} errors - Array de errores
     */
    showValidationSummary: function(errors) {
        if (!errors || errors.length === 0) return;
        
        let summaryElement = document.getElementById('validation-summary');
        if (!summaryElement) {
            summaryElement = document.createElement('div');
            summaryElement.id = 'validation-summary';
            summaryElement.className = 'alert alert-danger validation-summary';
            summaryElement.setAttribute('role', 'alert');
            summaryElement.setAttribute('aria-live', 'polite');
        }
        
        const errorList = errors.map(error => 
            `<li><strong>${error.field}:</strong> ${error.message}</li>`
        ).join('');
        
        summaryElement.innerHTML = `
            <h4 class="alert-heading">
                <i class="bi bi-exclamation-triangle me-2" aria-hidden="true"></i>
                Errores de Validación
            </h4>
            <p>Corrija los siguientes errores antes de continuar:</p>
            <ul class="mb-0">${errorList}</ul>
        `;
        
        // Insertar al inicio del formulario
        const form = document.querySelector('form.needs-validation');
        if (form && !document.getElementById('validation-summary')) {
            form.insertBefore(summaryElement, form.firstChild);
        }
        
        SGCM.ui.smoothScrollTo(summaryElement, 50);
    },

    /**
     * Oculta resumen de errores
     */
    hideValidationSummary: function() {
        const summaryElement = document.getElementById('validation-summary');
        if (summaryElement) {
            summaryElement.remove();
        }
    }
};

/* ============================================
   INICIALIZADORES
   ============================================ */

SGCM.init = {
    /**
     * Inicializa validación en tiempo real para formularios
     */
    formValidation: function() {
        const forms = document.querySelectorAll('.needs-validation');
        
        forms.forEach(form => {
            const fields = form.querySelectorAll('input, textarea, select');
            
            // Validación en tiempo real
            fields.forEach(field => {
                const debouncedValidation = SGCM.utils.debounce(() => {
                    const rules = {
                        required: field.hasAttribute('required'),
                        minLength: field.getAttribute('minlength'),
                        maxLength: field.getAttribute('maxlength')
                    };
                    SGCM.form.validateField(field, rules);
                }, 500);
                
                field.addEventListener('input', debouncedValidation);
                field.addEventListener('blur', debouncedValidation);
            });
            
            // Validación al enviar
            form.addEventListener('submit', function(event) {
                event.preventDefault();
                event.stopPropagation();
                
                const isValid = SGCM.form.validateForm(form);
                
                if (isValid) {
                    // Mostrar estado de carga
                    const submitBtn = form.querySelector('button[type="submit"]');
                    if (submitBtn) {
                        SGCM.ui.toggleButtonLoading(submitBtn, true);
                    }
                    
                    // Enviar formulario
                    setTimeout(() => {
                        form.submit();
                    }, 100);
                } else {
                    form.classList.add('was-validated');
                }
            });
        });
    },

    /**
     * Inicializa funcionalidades de accesibilidad
     */
    accessibility: function() {
        // Skip links
        const skipLink = document.createElement('a');
        skipLink.href = '#main-content';
        skipLink.textContent = 'Saltar al contenido principal';
        skipLink.className = 'visually-hidden-focusable btn btn-primary position-absolute top-0 start-0';
        skipLink.style.zIndex = '9999';
        document.body.insertBefore(skipLink, document.body.firstChild);
        
        // Navegación por teclado mejorada
        const interactiveElements = document.querySelectorAll('button, a, input, select, textarea, [tabindex]');
        
        interactiveElements.forEach(element => {
            element.addEventListener('focus', function() {
                // Asegurar que el elemento enfocado sea visible
                this.scrollIntoView({ 
                    behavior: 'smooth', 
                    block: 'nearest',
                    inline: 'nearest'
                });
            });
        });
        
        // Anuncios para lectores de pantalla
        const announcer = document.createElement('div');
        announcer.setAttribute('aria-live', 'polite');
        announcer.setAttribute('aria-atomic', 'true');
        announcer.className = 'visually-hidden';
        announcer.id = 'screen-reader-announcer';
        document.body.appendChild(announcer);
        
        // Auto-dismiss alerts para accesibilidad
        const alerts = document.querySelectorAll('.alert[role="alert"]');
        alerts.forEach(alert => {
            setTimeout(() => {
                if (alert.parentNode && typeof bootstrap !== 'undefined' && bootstrap.Alert) {
                    const bsAlert = new bootstrap.Alert(alert);
                    bsAlert.close();
                }
            }, SGCM.config.autoHideAlerts);
        });
    },

    /**
     * Inicializa tooltips y popovers de Bootstrap
     */
    bootstrapComponents: function() {
        // Inicializar tooltips
        if (typeof bootstrap !== 'undefined' && bootstrap.Tooltip) {
            const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"], [title]'));
            tooltipTriggerList.forEach(function (tooltipTriggerEl) {
                // Convertir title a data-bs-title para Bootstrap 5
                if (tooltipTriggerEl.hasAttribute('title') && !tooltipTriggerEl.hasAttribute('data-bs-title')) {
                    tooltipTriggerEl.setAttribute('data-bs-title', tooltipTriggerEl.getAttribute('title'));
                    tooltipTriggerEl.setAttribute('data-bs-toggle', 'tooltip');
                }
                new bootstrap.Tooltip(tooltipTriggerEl);
            });
        }
        
        // Inicializar popovers
        if (typeof bootstrap !== 'undefined' && bootstrap.Popover) {
            const popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
            popoverTriggerList.forEach(function (popoverTriggerEl) {
                new bootstrap.Popover(popoverTriggerEl);
            });
        }
    },

    /**
     * Inicializa atajos de teclado globales
     */
    keyboardShortcuts: function() {
        document.addEventListener('keydown', function(event) {
            // Ctrl/Cmd + S = Guardar (si hay formulario)
            if ((event.ctrlKey || event.metaKey) && event.key === 's') {
                event.preventDefault();
                const submitBtn = document.querySelector('button[type="submit"]');
                if (submitBtn && !submitBtn.disabled) {
                    submitBtn.click();
                }
            }
            
            // Escape = Cancelar/Cerrar
            if (event.key === 'Escape') {
                const cancelBtn = document.querySelector('.btn[data-bs-dismiss], .btn:contains("Cancelar")');
                if (cancelBtn) {
                    cancelBtn.click();
                } else {
                    // Si no hay botón cancelar, ir a lista principal
                    const backToListBtn = document.querySelector('a[href*="pacientes"]:not([href*="editar"]):not([href*="nuevo"])');
                    if (backToListBtn) {
                        backToListBtn.click();
                    }
                }
            }
            
            // F1 = Ayuda (placeholder)
            if (event.key === 'F1') {
                event.preventDefault();
                SGCM.ui.showNotification('Sistema de ayuda en desarrollo', 'info');
            }
        });
    },

    /**
     * Inicializa todas las funcionalidades
     */
    all: function() {
        // Esperar a que el DOM esté completamente cargado
        if (document.readyState === 'loading') {
            document.addEventListener('DOMContentLoaded', () => {
                this.executeInitializers();
            });
        } else {
            this.executeInitializers();
        }
    },

    /**
     * Ejecuta todos los inicializadores
     */
    executeInitializers: function() {
        try {
            console.log('🚀 Inicializando SGCM JavaScript...');
            
            this.accessibility();
            this.formValidation();
            this.bootstrapComponents();
            this.keyboardShortcuts();
            
            console.log('✅ SGCM JavaScript inicializado correctamente');
            
            // Notificar que el sistema está listo
            document.dispatchEvent(new CustomEvent('sgcm:ready', {
                detail: { version: '1.0.0', timestamp: new Date() }
            }));
            
        } catch (error) {
            console.error('❌ Error inicializando SGCM:', error);
            SGCM.ui.showNotification('Error inicializando el sistema. Recargue la página.', 'error');
        }
    }
};

/* ============================================
   EXPORTACIÓN Y AUTO-INICIALIZACIÓN
   ============================================ */

// Hacer SGCM disponible globalmente
window.SGCM = SGCM;

// Auto-inicializar cuando se carga el script
SGCM.init.all();

// Event listener para cuando el sistema está listo
document.addEventListener('sgcm:ready', function(event) {
    console.log('🎉 Sistema SGCM listo:', event.detail);
});

/* ============================================
   EXPORTACIÓN PARA MÓDULOS (SI SE USA)
   ============================================ */

if (typeof module !== 'undefined' && module.exports) {
    module.exports = SGCM;
}

if (typeof define === 'function' && define.amd) {
    define([], function() {
        return SGCM;
    });
}
