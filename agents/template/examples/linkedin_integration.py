#!/usr/bin/env python3
"""
LINKEDIN API INTEGRATION - FASE 3
=================================
Módulo para publicación automática en LinkedIn usando UGC API v2
Integra con el backend FastAPI existente para automatizar publicaciones.
"""

import requests
import json
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import base64
import mimetypes
from urllib.parse import quote

class LinkedInPublisher:
    """Cliente para publicar contenido en LinkedIn usando UGC API v2"""
    
    def __init__(self, access_token: str, person_id: str = None):
        """
        Inicializar cliente LinkedIn
        
        Args:
            access_token: Token de acceso OAuth 2.0 de LinkedIn
            person_id: ID del perfil de LinkedIn (se auto-detecta si no se proporciona)
        """
        self.access_token = access_token
        self.person_id = person_id
        self.base_url = "https://api.linkedin.com/v2"
        
        self.headers = {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json",
            "X-Restli-Protocol-Version": "2.0.0"
        }
        
        # Auto-detectar person_id si no se proporciona
        if not self.person_id:
            self.person_id = self._get_person_id()
    
    def _get_person_id(self) -> str:
        """Obtener el ID de la persona autenticada"""
        try:
            url = f"{self.base_url}/people/~"
            response = requests.get(url, headers=self.headers)
            
            if response.status_code == 200:
                person_data = response.json()
                person_id = person_data.get("id")
                print(f"✅ Person ID detectado: {person_id}")
                return person_id
            else:
                raise Exception(f"Error obteniendo person ID: {response.status_code}")
                
        except Exception as e:
            print(f"❌ Error detectando person ID: {e}")
            raise
    
    def upload_image(self, image_path: str) -> str:
        """
        Subir imagen a LinkedIn y obtener asset URN
        
        Args:
            image_path: Ruta local a la imagen
            
        Returns:
            Asset URN de la imagen subida
        """
        try:
            print(f"📤 Subiendo imagen: {image_path}")
            
            # Paso 1: Registrar upload
            upload_request = {
                "registerUploadRequest": {
                    "recipes": [
                        "urn:li:digitalmediaRecipe:feedshare-image"
                    ],
                    "owner": f"urn:li:person:{self.person_id}",
                    "serviceRelationships": [
                        {
                            "relationshipType": "OWNER",
                            "identifier": "urn:li:userGeneratedContent"
                        }
                    ]
                }
            }
            
            register_url = f"{self.base_url}/assets?action=registerUpload"
            register_response = requests.post(
                register_url, 
                headers=self.headers, 
                json=upload_request
            )
            
            if register_response.status_code != 200:
                raise Exception(f"Error registrando upload: {register_response.text}")
            
            register_data = register_response.json()
            upload_url = register_data["value"]["uploadMechanism"]["com.linkedin.digitalmedia.uploading.MediaUploadHttpRequest"]["uploadUrl"]
            asset_urn = register_data["value"]["asset"]
            
            # Paso 2: Subir archivo
            with open(image_path, 'rb') as image_file:
                image_data = image_file.read()
            
            upload_headers = {"Authorization": f"Bearer {self.access_token}"}
            upload_response = requests.post(upload_url, headers=upload_headers, data=image_data)
            
            if upload_response.status_code not in [200, 201]:
                raise Exception(f"Error subiendo imagen: {upload_response.text}")
            
            print(f"✅ Imagen subida exitosamente: {asset_urn}")
            return asset_urn
            
        except Exception as e:
            print(f"❌ Error subiendo imagen: {e}")
            raise
    
    def publish_post(self, content: str, image_path: str = None) -> Dict:
        """
        Publicar post en LinkedIn
        
        Args:
            content: Texto del post
            image_path: Ruta opcional a imagen para adjuntar
            
        Returns:
            Respuesta de LinkedIn API con detalles de la publicación
        """
        try:
            print(f"📝 Publicando post en LinkedIn...")
            print(f"📄 Contenido: {content[:100]}...")
            
            # Preparar payload base
            post_data = {
                "author": f"urn:li:person:{self.person_id}",
                "lifecycleState": "PUBLISHED",
                "specificContent": {
                    "com.linkedin.ugc.ShareContent": {
                        "shareCommentary": {
                            "text": content
                        }
                    }
                },
                "visibility": {
                    "com.linkedin.ugc.MemberNetworkVisibility": "PUBLIC"
                }
            }
            
            # Añadir imagen si se proporciona
            if image_path and os.path.exists(image_path):
                print(f"🖼️ Subiendo imagen: {image_path}")
                asset_urn = self.upload_image(image_path)
                
                post_data["specificContent"]["com.linkedin.ugc.ShareContent"]["shareMediaCategory"] = "IMAGE"
                post_data["specificContent"]["com.linkedin.ugc.ShareContent"]["media"] = [
                    {
                        "status": "READY",
                        "media": asset_urn
                    }
                ]
            else:
                post_data["specificContent"]["com.linkedin.ugc.ShareContent"]["shareMediaCategory"] = "NONE"
            
            # Publicar
            publish_url = f"{self.base_url}/ugcPosts"
            response = requests.post(publish_url, headers=self.headers, json=post_data)
            
            if response.status_code == 201:
                result = response.json()
                post_id = result.get("id", "unknown")
                print(f"✅ Post publicado exitosamente: {post_id}")
                return {
                    "success": True,
                    "post_id": post_id,
                    "linkedin_url": f"https://www.linkedin.com/feed/update/{post_id}",
                    "response": result
                }
            else:
                raise Exception(f"Error publicando: {response.status_code} - {response.text}")
                
        except Exception as e:
            print(f"❌ Error publicando post: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_profile_info(self) -> Dict:
        """Obtener información del perfil autenticado"""
        try:
            url = f"{self.base_url}/people/~:(id,firstName,lastName,profilePicture(displayImage~:playableStreams))"
            response = requests.get(url, headers=self.headers)
            
            if response.status_code == 200:
                return response.json()
            else:
                raise Exception(f"Error obteniendo perfil: {response.text}")
                
        except Exception as e:
            print(f"❌ Error obteniendo perfil: {e}")
            raise

class LinkedInConfig:
    """Configuración y gestión de credenciales LinkedIn"""
    
    def __init__(self, config_file: str = "linkedin_config.json"):
        self.config_file = config_file
        self.config = self._load_config()
    
    def _load_config(self) -> Dict:
        """Cargar configuración desde archivo JSON"""
        if os.path.exists(self.config_file):
            with open(self.config_file, 'r') as f:
                return json.load(f)
        else:
            # Crear archivo de configuración vacío
            default_config = {
                "client_id": "YOUR_LINKEDIN_CLIENT_ID",
                "client_secret": "YOUR_LINKEDIN_CLIENT_SECRET", 
                "access_token": "YOUR_LINKEDIN_ACCESS_TOKEN",
                "person_id": "",
                "instructions": {
                    "1": "Obtén tus credenciales en https://developer.linkedin.com/",
                    "2": "Crea una nueva aplicación LinkedIn",
                    "3": "Configura los permisos: w_member_social, r_liteprofile",
                    "4": "Obtén el access_token usando OAuth 2.0",
                    "5": "Actualiza este archivo con tus credenciales reales"
                }
            }
            with open(self.config_file, 'w') as f:
                json.dump(default_config, f, indent=2)
            
            print(f"📝 Archivo de configuración creado: {self.config_file}")
            print("🔑 Por favor, actualiza el archivo con tus credenciales reales de LinkedIn")
            return default_config
    
    def get_publisher(self) -> LinkedInPublisher:
        """Crear instancia de LinkedInPublisher con la configuración actual"""
        access_token = self.config.get("access_token")
        person_id = self.config.get("person_id")
        
        if not access_token or access_token == "YOUR_LINKEDIN_ACCESS_TOKEN":
            raise Exception("❌ Access token no configurado. Actualiza linkedin_config.json")
        
        return LinkedInPublisher(access_token, person_id)
    
    def test_connection(self) -> bool:
        """Probar conexión con LinkedIn API"""
        try:
            publisher = self.get_publisher()
            profile = publisher.get_profile_info()
            
            name = f"{profile.get('firstName', {}).get('localized', {}).get('en_US', 'N/A')} {profile.get('lastName', {}).get('localized', {}).get('en_US', 'N/A')}"
            print(f"✅ Conexión exitosa con LinkedIn")
            print(f"👤 Perfil: {name}")
            print(f"🆔 ID: {profile.get('id')}")
            return True
            
        except Exception as e:
            print(f"❌ Error probando conexión: {e}")
            return False

# ============================================================================
# FUNCIONES DE UTILIDAD
# ============================================================================

def setup_linkedin_integration(config_file: str = "linkedin_config.json") -> LinkedInConfig:
    """Configurar integración con LinkedIn"""
    print("🔧 Configurando integración con LinkedIn...")
    
    config = LinkedInConfig(config_file)
    
    # Probar conexión si las credenciales están configuradas
    if config.config.get("access_token") != "YOUR_LINKEDIN_ACCESS_TOKEN":
        if config.test_connection():
            print("✅ Integración LinkedIn configurada correctamente")
        else:
            print("⚠️  Credenciales configuradas pero conexión falló")
    else:
        print("📝 Credenciales pendientes de configuración")
    
    return config

def publish_approved_content(estados_file: str, config: LinkedInConfig) -> List[Dict]:
    """
    Publicar todo el contenido aprobado en LinkedIn
    
    Args:
        estados_file: Archivo JSON con estados de posts/imágenes
        config: Configuración de LinkedIn
        
    Returns:
        Lista de resultados de publicación
    """
    results = []
    
    try:
        # Leer estados
        with open(estados_file, 'r', encoding='utf-8') as f:
            estados = json.load(f)
        
        publisher = config.get_publisher()
        
        # Buscar posts aprobados
        posts_aprobados = [p for p in estados.get("posts", []) if p.get("estado") == "approved"]
        
        for post in posts_aprobados:
            try:
                # Buscar imagen asociada
                imagen_path = None
                imagen_id = post.get("imagen_id")
                
                if imagen_id:
                    for imagen in estados.get("imagenes", []):
                        if imagen.get("id") == imagen_id and imagen.get("estado") == "approved":
                            imagen_path = imagen.get("ruta")
                            break
                
                # Publicar
                result = publisher.publish_post(
                    content=post.get("contenido", ""),
                    image_path=imagen_path
                )
                
                result["post_local_id"] = post.get("id")
                results.append(result)
                
                # Actualizar estado a publicado si fue exitoso
                if result.get("success"):
                    post["estado"] = "published"
                    post["linkedin_post_id"] = result.get("post_id")
                    post["published_at"] = datetime.now().isoformat()
                
            except Exception as e:
                results.append({
                    "success": False,
                    "post_local_id": post.get("id"),
                    "error": str(e)
                })
        
        # Guardar estados actualizados
        with open(estados_file, 'w', encoding='utf-8') as f:
            json.dump(estados, f, ensure_ascii=False, indent=2)
        
        return results
        
    except Exception as e:
        print(f"❌ Error publicando contenido: {e}")
        return [{"success": False, "error": str(e)}]

# ============================================================================
# TESTING Y DEMO
# ============================================================================

if __name__ == "__main__":
    print("🚀 LinkedIn API Integration - Testing Mode")
    print("=" * 50)
    
    # Configurar
    config = setup_linkedin_integration()
    
    # Probar conexión
    if config.test_connection():
        print("\n🎉 ¡Listo para publicar en LinkedIn!")
        
        # Demo de publicación (descomenta para probar)
        # result = publisher.publish_post(
        #     content="🚀 Test post desde mi B2B Social Selling Agent! #AI #B2B #Marketing",
        #     image_path="path/to/image.png"  # opcional
        # )
        # print(f"Resultado: {result}")
    else:
        print("\n⚠️  Configura tus credenciales primero en linkedin_config.json")
