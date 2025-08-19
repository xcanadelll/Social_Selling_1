/**
 * FRONTEND INTERACTIVO - BOTONES FUNCIONALES
 * ==========================================
 * JavaScript que conecta botones HTML con backend FastAPI
 * Para que el usuario pueda aprobar/rechazar posts e imágenes
 */

class B2BAgent {
    constructor() {
        this.baseUrl = 'http://localhost:8000';
        this.init();
    }

    init() {
        console.log('🚀 B2B Agent JavaScript iniciado');
        this.setupEventListeners();
        this.checkServerConnection();
    }

    /**
     * Configurar event listeners para todos los botones
     */
    setupEventListeners() {
        // Event delegation para manejar todos los clics
        document.addEventListener('click', (event) => {
            const target = event.target;

            // Botones de aprobar
            if (target.classList.contains('btn-approve') || target.textContent.includes('APROBAR')) {
                event.preventDefault();
                this.handleApproval(target);
            }

            // Botones de rechazar
            if (target.classList.contains('btn-reject') || target.textContent.includes('RECHAZAR')) {
                event.preventDefault();
                this.handleRejection(target);
            }

            // Botón de actualizar datos
            if (target.textContent.includes('ACTUALIZAR') || target.id === 'btn-refresh') {
                event.preventDefault();
                this.refreshData();
            }
        });

        console.log('✅ Event listeners configurados');
    }

    /**
     * Manejar aprobación de posts e imágenes
     */
    async handleApproval(button) {
        try {
            // Extraer información del contexto del botón
            const type = this.getTypeFromContext(button);
            const id = this.getIdFromContext(button);

            if (!type || !id) {
                console.error('❌ No se pudo determinar el tipo o ID del elemento');
                this.showNotification('Error: Falta información del elemento', 'error');
                return;
            }

            console.log(`🔄 Aprobando ${type} con ID: ${id}`);
            
            // UI feedback inmediato
            this.showLoading(button, '⏳ Aprobando...');

            // Llamada al API
            const response = await fetch(`${this.baseUrl}/aprobar/${type}/${id}`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                }
            });

            if (response.ok) {
                const result = await response.json();
                
                // UI success feedback
                this.showSuccess(button, '✅ Aprobado');

                // Deshabilitar botón de rechazar si existe
                const rejectBtn = this.findRelatedButton(button, 'RECHAZAR');
                if (rejectBtn) {
                    rejectBtn.disabled = true;
                    rejectBtn.style.opacity = '0.5';
                }

                this.showNotification(`✅ ${type.toUpperCase()} aprobado exitosamente`, 'success');
                
                // Si es post, intentar publicar en LinkedIn
                if (type === 'post') {
                    setTimeout(() => this.publishToLinkedIn(id), 1000);
                }
                
            } else {
                const error = await response.json();
                throw new Error(error.detail || `Error HTTP: ${response.status}`);
            }
        } catch (error) {
            console.error('❌ Error en aprobación:', error);
            this.showError(button, '❌ Error');
            this.showNotification(`Error al aprobar: ${error.message}`, 'error');
        }
    }

    /**
     * Manejar rechazo de posts e imágenes
     */
    async handleRejection(button) {
        try {
            const type = this.getTypeFromContext(button);
            const id = this.getIdFromContext(button);

            if (!type || !id) {
                console.error('❌ No se pudo determinar el tipo o ID del elemento');
                this.showNotification('Error: Falta información del elemento', 'error');
                return;
            }

            console.log(`🔄 Rechazando ${type} con ID: ${id}`);
            
            // UI feedback inmediato
            this.showLoading(button, '⏳ Rechazando...');

            // Llamada al API
            const response = await fetch(`${this.baseUrl}/rechazar/${type}/${id}`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                }
            });

            if (response.ok) {
                const result = await response.json();
                
                // UI rejection feedback
                this.showError(button, '❌ Rechazado');

                // Deshabilitar botón de aprobar si existe
                const approveBtn = this.findRelatedButton(button, 'APROBAR');
                if (approveBtn) {
                    approveBtn.disabled = true;
                    approveBtn.style.opacity = '0.5';
                }

                this.showNotification(`❌ ${type.toUpperCase()} rechazado`, 'warning');
                
            } else {
                const error = await response.json();
                throw new Error(error.detail || `Error HTTP: ${response.status}`);
            }
        } catch (error) {
            console.error('❌ Error en rechazo:', error);
            this.showError(button, '❌ Error');
            this.showNotification(`Error al rechazar: ${error.message}`, 'error');
        }
    }

    /**
     * Extraer tipo del contexto del botón
     */
    getTypeFromContext(button) {
        // Buscar en data attributes
        if (button.dataset.type) return button.dataset.type;
        
        // Buscar en el contenedor padre
        const card = button.closest('.post-card, .image-card, .card');
        if (card) {
            if (card.classList.contains('post-card') || card.querySelector('.post-content')) {
                return 'post';
            }
            if (card.classList.contains('image-card') || card.querySelector('.image-content')) {
                return 'imagen';
            }
        }

        // Buscar por URL de página
        if (window.location.pathname.includes('posts')) return 'post';
        if (window.location.pathname.includes('imagenes')) return 'imagen';

        return null;
    }

    /**
     * Extraer ID del contexto del botón
     */
    getIdFromContext(button) {
        // Buscar en data attributes
        if (button.dataset.id) return button.dataset.id;
        
        // Buscar en el contenedor padre
        const card = button.closest('.post-card, .image-card, .card');
        if (card && card.dataset.id) return card.dataset.id;

        // Buscar en elemento con ID
        const idElement = button.closest('[data-id]');
        if (idElement) return idElement.dataset.id;

        // Buscar patrón en texto cercano
        const textContent = button.parentElement?.textContent || '';
        const idMatch = textContent.match(/(?:ID|#|Post|Imagen)\s*:?\s*(\d+)/i);
        if (idMatch) return idMatch[1];

        return null;
    }

    /**
     * Encontrar botón relacionado (aprobar/rechazar del mismo elemento)
     */
    findRelatedButton(currentButton, searchText) {
        const container = currentButton.closest('.post-card, .image-card, .card, .button-group');
        if (container) {
            const buttons = container.querySelectorAll('button');
            for (let btn of buttons) {
                if (btn !== currentButton && btn.textContent.includes(searchText)) {
                    return btn;
                }
            }
        }
        return null;
    }

    /**
     * Intentar publicar en LinkedIn después de aprobación
     */
    async publishToLinkedIn(postId) {
        try {
            console.log(`🔗 Intentando publicar post ${postId} en LinkedIn...`);
            
            const response = await fetch(`${this.baseUrl}/linkedin/publish/post/${postId}`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                }
            });

            if (response.ok) {
                const result = await response.json();
                if (result.success) {
                    this.showNotification(`🎉 Post ${postId} publicado en LinkedIn exitosamente!`, 'success');
                } else {
                    this.showNotification(`⚠️ Post aprobado pero no se pudo publicar en LinkedIn: ${result.message}`, 'warning');
                }
            } else {
                const error = await response.json();
                this.showNotification(`⚠️ Post aprobado pero falló publicación en LinkedIn`, 'warning');
            }
        } catch (error) {
            console.error('Error publicando en LinkedIn:', error);
            this.showNotification(`⚠️ Post aprobado pero no se pudo publicar en LinkedIn`, 'warning');
        }
    }

    /**
     * Verificar conexión con servidor
     */
    async checkServerConnection() {
        try {
            const response = await fetch(`${this.baseUrl}/health`);
            if (response.ok) {
                console.log('✅ Conexión con servidor establecida');
                this.showNotification('🚀 Sistema conectado y listo', 'success');
            } else {
                throw new Error('Server not responding');
            }
        } catch (error) {
            console.error('❌ Error conectando al servidor:', error);
            this.showNotification('❌ Error de conexión. Verifica que el servidor esté corriendo', 'error');
        }
    }

    /**
     * Actualizar/recargar datos
     */
    async refreshData() {
        try {
            console.log('🔄 Actualizando datos...');
            this.showNotification('🔄 Actualizando datos...', 'info');
            
            // Recargar la página para obtener datos frescos
            window.location.reload();
            
        } catch (error) {
            console.error('Error actualizando datos:', error);
            this.showNotification('Error al actualizar datos', 'error');
        }
    }

    // Métodos para feedback visual
    showLoading(button, text) {
        button.disabled = true;
        button.innerHTML = text;
        button.classList.add('loading');
    }

    showSuccess(button, text) {
        button.innerHTML = text;
        button.classList.remove('loading');
        button.classList.add('success');
        button.style.backgroundColor = '#28a745';
        button.style.color = 'white';
    }

    showError(button, text) {
        button.innerHTML = text;
        button.classList.remove('loading');
        button.classList.add('error');
        button.style.backgroundColor = '#dc3545';
        button.style.color = 'white';
    }

    showNotification(message, type = 'info') {
        // Crear notificación toast
        const notification = document.createElement('div');
        notification.className = `notification notification-${type}`;
        notification.innerHTML = `
            <span class="notification-icon">${this.getNotificationIcon(type)}</span>
            <span class="notification-message">${message}</span>
        `;

        // Estilos
        notification.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            background: ${this.getNotificationColor(type)};
            color: white;
            padding: 12px 20px;
            border-radius: 5px;
            box-shadow: 0 4px 12px rgba(0,0,0,0.15);
            z-index: 9999;
            max-width: 400px;
            opacity: 0;
            transform: translateX(100%);
            transition: all 0.3s ease;
        `;

        document.body.appendChild(notification);

        // Animar entrada
        setTimeout(() => {
            notification.style.opacity = '1';
            notification.style.transform = 'translateX(0)';
        }, 10);

        // Auto-remove
        setTimeout(() => {
            notification.style.opacity = '0';
            notification.style.transform = 'translateX(100%)';
            setTimeout(() => notification.remove(), 300);
        }, 4000);
    }

    getNotificationIcon(type) {
        const icons = {
            success: '✅',
            error: '❌',
            warning: '⚠️',
            info: 'ℹ️'
        };
        return icons[type] || 'ℹ️';
    }

    getNotificationColor(type) {
        const colors = {
            success: '#28a745',
            error: '#dc3545',
            warning: '#ffc107',
            info: '#17a2b8'
        };
        return colors[type] || '#17a2b8';
    }
}

// Inicializar cuando el DOM esté listo
document.addEventListener('DOMContentLoaded', () => {
    window.b2bAgent = new B2BAgent();
    console.log('🎯 B2B Agent inicializado y listo para funcionar');
});

// También inicializar si el DOM ya está cargado
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => {
        window.b2bAgent = new B2BAgent();
    });
} else {
    window.b2bAgent = new B2BAgent();
}
