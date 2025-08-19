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
            if (target.classList.contains('btn-approve')) {
                event.preventDefault();
                this.handleApproval(target);
            }

            // Botones de rechazar
            if (target.classList.contains('btn-reject')) {
                event.preventDefault();
                this.handleRejection(target);
            }

    /**
     * Manejar aprobación de posts e imágenes
     */
    async handleApproval(button) {
        try {
            // Extraer información del data
            const type = button.dataset.type || this.getTypeFromContext(button);
            const id = button.dataset.id || this.getIdFromContext(button);

            if (!type || !id) {
                console.error('❌ No se pudo determinar el tipo o ID del elemento');
                this.showError('Error: Falta información del elemento');
                return;
            }

            console.log(`🔄 Aprobando ${type} con ID: ${id}`);
            
            // UI feedback inmediato
            this.showLoading(button, '⏳ Aprobando...');

            // Llamada al API (corrigiendo endpoint)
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
                this.updateItemStatus(type, id, 'approved');

                // Deshabilitar botón de rechazar si existe
                const rejectBtn = this.findRelatedButton(button, 'btn-reject');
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
            const type = button.dataset.type || this.getTypeFromContext(button);
            const id = button.dataset.id || this.getIdFromContext(button);

            if (!type || !id) {
                console.error('❌ No se pudo determinar el tipo o ID del elemento');
                this.showError('Error: Falta información del elemento');
                return;
            }

            console.log(`🔄 Rechazando ${type} con ID: ${id}`);
            
            // UI feedback inmediato
            this.showLoading(button, '⏳ Rechazando...');

            // Llamada al API (corrigiendo endpoint)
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
                this.updateItemStatus(type, id, 'rejected');

                // Deshabilitar botón de aprobar si existe
                const approveBtn = this.findRelatedButton(button, 'btn-approve');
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
     * Aprobar un item (post o imagen)
     */
    async aprobarItem(itemType, itemId, buttonElement) {
        try {
            this.showLoading(buttonElement, '⏳');
            
            const response = await fetch(`${this.baseUrl}/approve/${itemType}/${itemId}`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                }
            });

            const result = await response.json();

            if (response.ok && result.success) {
                this.showSuccess(buttonElement, '✅ Aprobado');
                this.updateItemStatus(itemType, itemId, 'approved');
                this.showNotification(`${itemType.toUpperCase()} ${itemId} aprobado correctamente`, 'success');
            } else {
                throw new Error(result.message || 'Error al aprobar');
            }
        } catch (error) {
            console.error('Error aprobando item:', error);
            this.showError(buttonElement, '❌ Error');
            this.showNotification(`Error al aprobar ${itemType}: ${error.message}`, 'error');
        }
    }

    /**
     * Rechazar un item (post o imagen)
     */
    async rechazarItem(itemType, itemId, buttonElement) {
        try {
            this.showLoading(buttonElement, '⏳');
            
            const response = await fetch(`${this.baseUrl}/reject/${itemType}/${itemId}`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                }
            });

            const result = await response.json();

            if (response.ok && result.success) {
                this.showError(buttonElement, '❌ Rechazado');
                this.updateItemStatus(itemType, itemId, 'rejected');
                this.showNotification(`${itemType.toUpperCase()} ${itemId} rechazado`, 'warning');
            } else {
                throw new Error(result.message || 'Error al rechazar');
            }
        } catch (error) {
            console.error('Error rechazando item:', error);
            this.showError(buttonElement, '❌ Error');
            this.showNotification(`Error al rechazar ${itemType}: ${error.message}`, 'error');
        }
    }

    /**
     * Cargar datos del backend
     */
    async loadData() {
        try {
            const [postsResponse, imagenesResponse] = await Promise.all([
                fetch(`${this.baseUrl}/posts`),
                fetch(`${this.baseUrl}/imagenes`)
            ]);

            const posts = await postsResponse.json();
            const imagenes = await imagenesResponse.json();

            console.log('📊 Datos cargados:', { posts: posts.total, imagenes: imagenes.total });
            this.updateDataDisplay(posts, imagenes);
            
        } catch (error) {
            console.error('Error cargando datos:', error);
            this.showNotification('Error al cargar datos del servidor', 'error');
        }
    }

    /**
     * Sincronizar datos con archivos
     */
    async sincronizar() {
        try {
            const response = await fetch(`${this.baseUrl}/sync`);
            const result = await response.json();

            if (result.success) {
                this.showNotification(`Sincronización completada: ${result.posts_detectados} posts, ${result.imagenes_detectadas} imágenes`, 'success');
                this.loadData(); // Recargar datos
            } else {
                throw new Error('Error en sincronización');
            }
        } catch (error) {
            console.error('Error sincronizando:', error);
            this.showNotification('Error en sincronización', 'error');
        }
    }

    /**
     * Actualizar estado visual de un item
     */
    updateItemStatus(itemType, itemId, newStatus) {
        const statusElements = document.querySelectorAll(`.status-${itemType}-${itemId}`);
        statusElements.forEach(element => {
            element.textContent = this.getStatusText(newStatus);
            element.className = `status-${itemType}-${itemId} status ${newStatus}`;
        });
    }

    /**
     * Actualizar display de datos en la interfaz
     */
    updateDataDisplay(posts, imagenes) {
        // Actualizar contadores
        const postCount = document.getElementById('post-count');
        const imageCount = document.getElementById('image-count');
        
        if (postCount) postCount.textContent = posts.total || 0;
        if (imageCount) imageCount.textContent = imagenes.total || 0;

        // Actualizar timestamp
        const lastUpdate = document.getElementById('last-update');
        if (lastUpdate) {
            lastUpdate.textContent = new Date().toLocaleString();
        }
    }

    /**
     * Obtener texto de estado
     */
    getStatusText(status) {
        const statusMap = {
            'pending_approval': '⏳ Pendiente',
            'approved': '✅ Aprobado',
            'rejected': '❌ Rechazado',
            'published': '📤 Publicado'
        };
        return statusMap[status] || status;
    }

    /**
     * Mostrar estado de carga en botón
     */
    showLoading(button, text) {
        button.disabled = true;
        button.textContent = text;
        button.style.opacity = '0.7';
    }

    /**
     * Mostrar éxito en botón
     */
    showSuccess(button, text) {
        button.disabled = false;
        button.textContent = text;
        button.style.opacity = '1';
        button.style.backgroundColor = '#28a745';
        button.style.color = 'white';
    }

    /**
     * Mostrar error en botón
     */
    showError(button, text) {
        button.disabled = false;
        button.textContent = text;
        button.style.opacity = '1';
        button.style.backgroundColor = '#dc3545';
        button.style.color = 'white';
    }

    /**
     * Mostrar notificación global
     */
    showNotification(message, type = 'info') {
        // Crear elemento de notificación
        const notification = document.createElement('div');
        notification.className = `notification ${type}`;
        notification.innerHTML = `
            <div class="notification-content">
                ${this.getNotificationIcon(type)} ${message}
                <button class="notification-close" onclick="this.parentElement.parentElement.remove()">×</button>
            </div>
        `;

        // Añadir estilos inline si no existen
        if (!document.getElementById('notification-styles')) {
            const style = document.createElement('style');
            style.id = 'notification-styles';
            style.textContent = `
                .notification {
                    position: fixed;
                    top: 20px;
                    right: 20px;
                    padding: 15px;
                    border-radius: 5px;
                    z-index: 9999;
                    max-width: 400px;
                    box-shadow: 0 2px 10px rgba(0,0,0,0.2);
                    animation: slideIn 0.3s ease-out;
                }
                .notification.success { background: #d4edda; color: #155724; border: 1px solid #c3e6cb; }
                .notification.error { background: #f8d7da; color: #721c24; border: 1px solid #f5c6cb; }
                .notification.warning { background: #fff3cd; color: #856404; border: 1px solid #ffeeba; }
                .notification.info { background: #d1ecf1; color: #0c5460; border: 1px solid #bee5eb; }
                .notification-content { display: flex; justify-content: space-between; align-items: center; }
                .notification-close { background: none; border: none; font-size: 18px; cursor: pointer; margin-left: 10px; }
                @keyframes slideIn { from { transform: translateX(100%); } to { transform: translateX(0); } }
            `;
            document.head.appendChild(style);
        }

        document.body.appendChild(notification);

        // Auto-remover después de 5 segundos
        setTimeout(() => {
            if (notification.parentElement) {
                notification.remove();
            }
        }, 5000);
    }

    /**
     * Obtener icono para notificación
     */
    getNotificationIcon(type) {
        const icons = {
            success: '✅',
            error: '❌',
            warning: '⚠️',
            info: 'ℹ️'
        };
        return icons[type] || 'ℹ️';
    }

    /**
     * Verificar estado del servidor
     */
    async checkServerStatus() {
        try {
            const response = await fetch(`${this.baseUrl}/health`);
            const result = await response.json();
            
            if (result.status === 'healthy') {
                console.log('✅ Servidor conectado correctamente');
                return true;
            }
        } catch (error) {
            console.error('❌ Error conectando con servidor:', error);
            this.showNotification('Error de conexión con el servidor. Verifica que esté corriendo en localhost:8000', 'error');
            return false;
        }
    }
}

// ============================================================================
// FUNCIONES GLOBALES (para compatibilidad con HTML existente)
// ============================================================================

let agent;

/**
 * Inicializar cuando la página carga
 */
document.addEventListener('DOMContentLoaded', function() {
    agent = new B2BSocialAgent();
    
    // Verificar conexión con servidor
    agent.checkServerStatus();
});

/**
 * Funciones globales para compatibilidad con onclick en HTML
 */
window.aprobarPost = function(postId) {
    if (agent) agent.aprobarItem('post', postId, event.target);
};

window.rechazarPost = function(postId) {
    if (agent) agent.rechazarItem('post', postId, event.target);
};

window.aprobarImagen = function(imagenId) {
    if (agent) agent.aprobarItem('imagen', imagenId, event.target);
};

window.rechazarImagen = function(imagenId) {
    if (agent) agent.rechazarItem('imagen', imagenId, event.target);
};

window.actualizarDatos = function() {
    if (agent) agent.loadData();
};

window.sincronizarDatos = function() {
    if (agent) agent.sincronizar();
};

// Exportar para uso en módulos
if (typeof module !== 'undefined' && module.exports) {
    module.exports = B2BSocialAgent;
}
