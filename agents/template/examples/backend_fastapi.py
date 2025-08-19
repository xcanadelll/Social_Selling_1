#!/usr/bin/env python3
"""
BACKEND FASTAPI - FASE 1
========================
Servidor FastAPI básico para manejar aprobaciones de posts/imágenes
y servir la interfaz HTML existente de forma interactiva.
"""

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, JSONResponse
import json
import os
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional

# LinkedIn integration import
try:
    from linkedin_integration import LinkedInConfig, publish_approved_content
    LINKEDIN_AVAILABLE = True
except ImportError as e:
    print(f"⚠️  LinkedIn integration no disponible: {e}")
    LINKEDIN_AVAILABLE = False

# Inicializar FastAPI
app = FastAPI(
    title="B2B Social Selling Agent API",
    description="API para gestionar aprobaciones y publicación de contenido",
    version="1.0.0"
)

# Rutas y archivos
BASE_DIR = Path(__file__).parent
INTERFAZ_DIR = BASE_DIR / "interfaz_usuario"
ESTADOS_FILE = BASE_DIR / "estados.json"
LOGS_DIR = BASE_DIR / "logs"
LOGS_DIR.mkdir(exist_ok=True)

# Montar archivos estáticos
if INTERFAZ_DIR.exists():
    app.mount("/static", StaticFiles(directory=INTERFAZ_DIR), name="static")

class EstadosManager:
    """Gestor simple de estados usando JSON"""
    
    def __init__(self, archivo: str = ESTADOS_FILE):
        self.archivo = archivo
        self._inicializar_estados()
    
    def _inicializar_estados(self):
        """Crear archivo de estados inicial si no existe"""
        if not os.path.exists(self.archivo):
            estados_iniciales = {
                "posts": [],
                "imagenes": [],
                "publicaciones": [],
                "metadata": {
                    "version": "1.0",
                    "ultima_actualizacion": datetime.now().isoformat()
                }
            }
            self._guardar_estados(estados_iniciales)
            print(f"📄 Archivo de estados creado: {self.archivo}")
    
    def leer_estados(self) -> Dict:
        """Leer estados desde archivo JSON"""
        try:
            with open(self.archivo, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"❌ Error leyendo estados: {e}")
            return {"posts": [], "imagenes": [], "publicaciones": []}
    
    def _guardar_estados(self, estados: Dict):
        """Guardar estados a archivo JSON"""
        try:
            estados["metadata"]["ultima_actualizacion"] = datetime.now().isoformat()
            with open(self.archivo, 'w', encoding='utf-8') as f:
                json.dump(estados, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"❌ Error guardando estados: {e}")
    
    def actualizar_estado_post(self, post_id: str, nuevo_estado: str) -> bool:
        """Actualizar estado de un post específico"""
        estados = self.leer_estados()
        
        for post in estados["posts"]:
            if post.get("id") == post_id:
                post["estado"] = nuevo_estado
                post["timestamp_actualizacion"] = datetime.now().isoformat()
                self._guardar_estados(estados)
                return True
        return False
    
    def actualizar_estado_imagen(self, imagen_id: str, nuevo_estado: str) -> bool:
        """Actualizar estado de una imagen específica"""
        estados = self.leer_estados()
        
        for imagen in estados["imagenes"]:
            if imagen.get("id") == imagen_id:
                imagen["estado"] = nuevo_estado
                imagen["timestamp_actualizacion"] = datetime.now().isoformat()
                self._guardar_estados(estados)
                return True
        return False

# Inicializar gestor de estados
estados_manager = EstadosManager()

# ============================================================================
# ENDPOINTS PRINCIPALES
# ============================================================================

@app.get("/")
async def root():
    """Página principal - redirigir al panel de control"""
    return HTMLResponse("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>B2B Social Selling Agent</title>
        <meta charset="utf-8">
    </head>
    <body>
        <h1>🚀 B2B Social Selling Agent - Backend Activo</h1>
        <p><strong>Estado:</strong> ✅ Servidor funcionando correctamente</p>
        <p><strong>Versión:</strong> FastAPI 1.0.0</p>
        <hr>
        <h3>📋 Enlaces rápidos:</h3>
        <ul>
            <li><a href="/static/panel_control.html">📊 Panel de Control Principal</a></li>
            <li><a href="/static/posts_generados.html">📝 Posts Generados</a></li>
            <li><a href="/static/imagenes.html">🎨 Imágenes</a></li>
            <li><a href="/posts">📋 API: Ver Posts</a></li>
            <li><a href="/imagenes">🖼️ API: Ver Imágenes</a></li>
            <li><a href="/docs">📖 Documentación API</a></li>
        </ul>
    </body>
    </html>
    """)

@app.get("/posts")
async def listar_posts():
    """GET /posts - Listar todos los posts y sus estados"""
    try:
        estados = estados_manager.leer_estados()
        return JSONResponse({
            "success": True,
            "posts": estados.get("posts", []),
            "total": len(estados.get("posts", []))
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al leer posts: {str(e)}")

@app.get("/imagenes")
async def listar_imagenes():
    """GET /imagenes - Listar todas las imágenes y sus estados"""
    try:
        estados = estados_manager.leer_estados()
        return JSONResponse({
            "success": True,
            "imagenes": estados.get("imagenes", []),
            "total": len(estados.get("imagenes", []))
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al leer imágenes: {str(e)}")

@app.post("/approve/{item_type}/{item_id}")
async def aprobar_item(item_type: str, item_id: str):
    """POST /approve/{post|imagen}/{id} - Aprobar un post o imagen"""
    try:
        if item_type == "post":
            success = estados_manager.actualizar_estado_post(item_id, "approved")
        elif item_type == "imagen":
            success = estados_manager.actualizar_estado_imagen(item_id, "approved")
        else:
            raise HTTPException(status_code=400, detail="Tipo debe ser 'post' o 'imagen'")
        
        if success:
            return JSONResponse({
                "success": True,
                "message": f"{item_type.title()} {item_id} aprobado correctamente",
                "timestamp": datetime.now().isoformat()
            })
        else:
            raise HTTPException(status_code=404, detail=f"{item_type.title()} {item_id} no encontrado")
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al aprobar {item_type}: {str(e)}")

@app.post("/reject/{item_type}/{item_id}")
async def rechazar_item(item_type: str, item_id: str):
    """POST /reject/{post|imagen}/{id} - Rechazar un post o imagen"""
    try:
        if item_type == "post":
            success = estados_manager.actualizar_estado_post(item_id, "rejected")
        elif item_type == "imagen":
            success = estados_manager.actualizar_estado_imagen(item_id, "rejected")
        else:
            raise HTTPException(status_code=400, detail="Tipo debe ser 'post' o 'imagen'")
        
        if success:
            return JSONResponse({
                "success": True,
                "message": f"{item_type.title()} {item_id} rechazado",
                "timestamp": datetime.now().isoformat()
            })
        else:
            raise HTTPException(status_code=404, detail=f"{item_type.title()} {item_id} no encontrado")
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al rechazar {item_type}: {str(e)}")

@app.get("/status/{item_type}/{item_id}")
async def ver_estado(item_type: str, item_id: str):
    """GET /status/{post|imagen}/{id} - Ver estado actual de un item"""
    try:
        estados = estados_manager.leer_estados()
        
        if item_type == "post":
            items = estados.get("posts", [])
        elif item_type == "imagen":
            items = estados.get("imagenes", [])
        else:
            raise HTTPException(status_code=400, detail="Tipo debe ser 'post' o 'imagen'")
        
        for item in items:
            if item.get("id") == item_id:
                return JSONResponse({
                    "success": True,
                    "item_type": item_type,
                    "item_id": item_id,
                    "estado": item.get("estado", "unknown"),
                    "item": item
                })
        
        raise HTTPException(status_code=404, detail=f"{item_type.title()} {item_id} no encontrado")
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al ver estado: {str(e)}")

@app.get("/sync")
async def sincronizar_con_archivos():
    """GET /sync - Sincronizar estados con archivos HTML existentes"""
    try:
        posts_detectados = []
        imagenes_detectadas = []
        
        # Leer archivos HTML existentes para detectar posts e imágenes
        panel_file = INTERFAZ_DIR / "panel_control.html" 
        posts_file = INTERFAZ_DIR / "posts_generados.html"
        imagenes_file = INTERFAZ_DIR / "imagenes.html"
        imagenes_dir = INTERFAZ_DIR / "imagenes_generadas"
        
        # Detectar posts desde HTML (implementación básica)
        if posts_file.exists():
            # Simulación: crear posts de ejemplo basados en archivos existentes
            for i in range(1, 3):  # Asumir 2 posts por defecto
                posts_detectados.append({
                    "id": f"post_{i}",
                    "titulo": f"Post {i} detectado desde archivo",
                    "contenido": "Contenido detectado desde archivo HTML",
                    "estado": "pending_approval",
                    "imagen_id": f"imagen_{i}",
                    "timestamp_creacion": datetime.now().isoformat()
                })
        
        # Detectar imágenes desde directorio
        if imagenes_dir.exists():
            for i, archivo in enumerate(imagenes_dir.glob("*.png"), 1):
                imagenes_detectadas.append({
                    "id": f"imagen_{i}",
                    "archivo": archivo.name,
                    "estado": "pending_approval",
                    "post_id": f"post_{i}",
                    "ruta": str(archivo),
                    "timestamp_creacion": datetime.now().isoformat()
                })
        
        # Actualizar estados
        estados = estados_manager.leer_estados()
        
        # Solo añadir si no existen ya
        for post in posts_detectados:
            if not any(p.get("id") == post["id"] for p in estados.get("posts", [])):
                estados.setdefault("posts", []).append(post)
        
        for imagen in imagenes_detectadas:
            if not any(i.get("id") == imagen["id"] for i in estados.get("imagenes", [])):
                estados.setdefault("imagenes", []).append(imagen)
        
        estados_manager._guardar_estados(estados)
        
        return JSONResponse({
            "success": True,
            "message": "Sincronización completada",
            "posts_detectados": len(posts_detectados),
            "imagenes_detectadas": len(imagenes_detectadas),
            "timestamp": datetime.now().isoformat()
        })
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error en sincronización: {str(e)}")

@app.get("/health")
async def health_check():
    """GET /health - Verificar estado del servidor"""
    return JSONResponse({
        "status": "healthy",
        "message": "Backend FastAPI funcionando correctamente",
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0",
        "linkedin_available": LINKEDIN_AVAILABLE
    })

# ============================================================================
# ENDPOINTS LINKEDIN - FASE 3
# ============================================================================

@app.get("/linkedin/status")
async def linkedin_status():
    """GET /linkedin/status - Verificar estado de la integración LinkedIn"""
    if not LINKEDIN_AVAILABLE:
        return JSONResponse({
            "success": False,
            "message": "LinkedIn integration no disponible",
            "instructions": "Instala dependencias: pip install requests"
        })
    
    try:
        config = LinkedInConfig()
        connection_ok = config.test_connection()
        
        return JSONResponse({
            "success": connection_ok,
            "linkedin_available": True,
            "config_file": config.config_file,
            "credentials_configured": config.config.get("access_token") != "YOUR_LINKEDIN_ACCESS_TOKEN",
            "message": "LinkedIn ready" if connection_ok else "Credenciales pendientes"
        })
    except Exception as e:
        return JSONResponse({
            "success": False,
            "error": str(e),
            "message": "Error verificando LinkedIn"
        })

@app.post("/linkedin/publish/all")
async def publish_all_approved():
    """POST /linkedin/publish/all - Publicar todo el contenido aprobado"""
    if not LINKEDIN_AVAILABLE:
        raise HTTPException(status_code=503, detail="LinkedIn integration no disponible")
    
    try:
        config = LinkedInConfig()
        results = publish_approved_content(str(ESTADOS_FILE), config)
        
        successful = [r for r in results if r.get("success")]
        failed = [r for r in results if not r.get("success")]
        
        return JSONResponse({
            "success": len(successful) > 0,
            "published": len(successful),
            "failed": len(failed),
            "results": results,
            "message": f"Publicadas {len(successful)} de {len(results)} publicaciones"
        })
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error publicando: {str(e)}")

@app.post("/linkedin/publish/{post_id}")
async def publish_single_post(post_id: str):
    """POST /linkedin/publish/{post_id} - Publicar un post específico"""
    if not LINKEDIN_AVAILABLE:
        raise HTTPException(status_code=503, detail="LinkedIn integration no disponible")
    
    try:
        # Leer estados
        estados = estados_manager.leer_estados()
        
        # Buscar el post
        post = None
        for p in estados.get("posts", []):
            if p.get("id") == post_id:
                post = p
                break
        
        if not post:
            raise HTTPException(status_code=404, detail=f"Post {post_id} no encontrado")
        
        if post.get("estado") != "approved":
            raise HTTPException(status_code=400, detail=f"Post {post_id} no está aprobado")
        
        # Buscar imagen asociada
        imagen_path = None
        imagen_id = post.get("imagen_id")
        
        if imagen_id:
            for imagen in estados.get("imagenes", []):
                if imagen.get("id") == imagen_id and imagen.get("estado") == "approved":
                    imagen_path = imagen.get("ruta")
                    break
        
        # Publicar
        config = LinkedInConfig()
        publisher = config.get_publisher()
        
        result = publisher.publish_post(
            content=post.get("contenido", ""),
            image_path=imagen_path
        )
        
        # Actualizar estado si fue exitoso
        if result.get("success"):
            estados_manager.actualizar_estado_post(post_id, "published")
            
            # Actualizar datos adicionales
            estados = estados_manager.leer_estados()
            for p in estados.get("posts", []):
                if p.get("id") == post_id:
                    p["linkedin_post_id"] = result.get("post_id")
                    p["published_at"] = datetime.now().isoformat()
                    break
            estados_manager._guardar_estados(estados)
        
        return JSONResponse({
            "success": result.get("success"),
            "post_id": post_id,
            "linkedin_post_id": result.get("post_id"),
            "linkedin_url": result.get("linkedin_url"),
            "message": "Post publicado exitosamente" if result.get("success") else "Error en publicación",
            "error": result.get("error")
        })
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error publicando post: {str(e)}")

@app.get("/linkedin/config")
async def get_linkedin_config():
    """GET /linkedin/config - Obtener estado de configuración LinkedIn"""
    if not LINKEDIN_AVAILABLE:
        return JSONResponse({
            "success": False,
            "message": "LinkedIn integration no disponible"
        })
    
    try:
        config = LinkedInConfig()
        
        # No exponer credenciales sensibles
        safe_config = {
            "config_file": config.config_file,
            "client_id_configured": bool(config.config.get("client_id") and config.config["client_id"] != "YOUR_LINKEDIN_CLIENT_ID"),
            "client_secret_configured": bool(config.config.get("client_secret") and config.config["client_secret"] != "YOUR_LINKEDIN_CLIENT_SECRET"),
            "access_token_configured": bool(config.config.get("access_token") and config.config["access_token"] != "YOUR_LINKEDIN_ACCESS_TOKEN"),
            "person_id": config.config.get("person_id", ""),
            "instructions": config.config.get("instructions", {})
        }
        
        return JSONResponse({
            "success": True,
            "config": safe_config
        })
        
    except Exception as e:
        return JSONResponse({
            "success": False,
            "error": str(e)
        })

# ============================================================================
# PUNTO DE ENTRADA
# ============================================================================

if __name__ == "__main__":
    import uvicorn
    print("🚀 Iniciando servidor FastAPI...")
    print("📊 Panel de control: http://localhost:8000")
    print("📖 Documentación API: http://localhost:8000/docs")
    print("🔄 Presiona Ctrl+C para detener")
    
    uvicorn.run(
        "backend_fastapi:app", 
        host="127.0.0.1", 
        port=8000, 
        reload=True,
        log_level="info"
    )
