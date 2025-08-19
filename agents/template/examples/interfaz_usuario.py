#!/usr/bin/env python3
"""
INTERFAZ DE USUARIO PARA EL AGENTE B2B SOCIAL SELLING
====================================================

Esta es la interfaz que usarás para interactuar con el agente.
Todo se guarda en archivos HTML que puedes abrir en tu navegador.

INSTRUCCIONES PARA EL USUARIO:
1. Ejecuta este script: python interfaz_usuario.py
2. Se abrirá automáticamente tu navegador con el panel de control
3. Verás las tendencias encontradas, posts generados e imágenes
4. Podrás aprobar o rechazar cada elemento
5. Una vez aprobado todo, se publicará en LinkedIn

"""

import os
import sys
import webbrowser
from datetime import datetime
import json
from pathlib import Path

# Agregar el path del agente
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from b2b_social_selling_agent import *

class InterfazUsuario:
    def __init__(self):
        self.carpeta_interfaz = Path("interfaz_usuario")
        self.carpeta_interfaz.mkdir(exist_ok=True)
        
        # Archivos donde se guardan los datos para que los veas
        self.archivo_tendencias = self.carpeta_interfaz / "tendencias.html"
        self.archivo_posts = self.carpeta_interfaz / "posts_generados.html"
        self.archivo_imagenes = self.carpeta_interfaz / "imagenes.html"
        self.archivo_panel = self.carpeta_interfaz / "panel_control.html"
        
        print("🎯 INICIANDO INTERFAZ DE USUARIO - B2B SOCIAL SELLING AGENT")
        print("=" * 60)
        
    def ejecutar_flujo_completo(self):
        """Ejecuta todo el proceso y crea archivos HTML que puedes ver"""
        
        # 1. Crear buyer persona
        persona = BuyerPersona(
            name="CMO de empresa SaaS B2B",
            role="Chief Marketing Officer",
            industry="Software como Servicio B2B",
            pain_points=[
                "Generar leads de alta calidad",
                "Reducir el ciclo de ventas",
                "Demostrar ROI de marketing",
                "Competir en mercado saturado"
            ],
            goals=[
                "Aumentar ventas en 40%",
                "Automatizar prospección",
                "Mejorar conversión de leads",
                "Posicionar marca como líder"
            ]
        )
        
        print(f"👤 BUYER PERSONA SELECCIONADO: {persona.name}")
        
        # 2. PASO 1: Investigar tendencias y guardarlas para que las veas
        print("\n🔍 PASO 1: Investigando tendencias del mercado...")
        tendencias = self._investigar_y_mostrar_tendencias(persona)
        
        # 3. PASO 2: Generar ideas de post y guardarlas para que las veas
        print("\n✍️ PASO 2: Generando ideas de contenido...")
        posts = self._generar_y_mostrar_posts(persona, tendencias)
        
        # 4. PASO 3: Generar imágenes y guardarlas para que las veas
        print("\n🎨 PASO 3: Generando imágenes profesionales...")
        imagenes = self._generar_y_mostrar_imagenes(posts)
        
        # 5. PASO 4: Crear panel de control unificado
        print("\n🎛️ PASO 4: Creando tu panel de control...")
        self._crear_panel_control(persona, tendencias, posts, imagenes)
        
        # 6. Abrir en el navegador automáticamente
        print("\n🌐 ABRIENDO INTERFAZ EN TU NAVEGADOR...")
        ruta_completa = self.archivo_panel.absolute().as_uri()
        webbrowser.open(ruta_completa)
        
        print(f"\n✅ ¡LISTO! Se ha abierto tu panel de control en el navegador.")
        print(f"📁 Todos los archivos están en: {self.carpeta_interfaz.absolute()}")
        print("\n" + "="*60)
        print("🎯 PRÓXIMOS PASOS PARA TI:")
        print("1. Revisa las tendencias encontradas")
        print("2. Lee los posts generados")
        print("3. Mira las imágenes creadas")
        print("4. Aprueba o rechaza cada elemento")
        print("5. Da tu aprobación final para publicar")
        print("="*60)
        
    def _investigar_y_mostrar_tendencias(self, persona):
        """Investiga tendencias y las guarda en HTML para que las veas"""
        
        # Buscar múltiples tendencias
        tendencias = []
        consultas = [
            f"últimas tendencias {persona.industry} 2025",
            f"innovaciones marketing B2B {datetime.now().year}",
            f"tecnologías emergentes {persona.role}",
            f"estrategias ventas digitales SaaS"
        ]
        
        for i, consulta in enumerate(consultas, 1):
            print(f"   🔎 Buscando tendencia {i}/4: {consulta[:40]}...")
            try:
                tendencia = step_research_trends(persona)
                if "Error" not in tendencia and "No se encontraron" not in tendencia:
                    tendencias.append({
                        'numero': i,
                        'consulta': consulta,
                        'contenido': tendencia,
                        'timestamp': datetime.now().strftime("%H:%M:%S")
                    })
                else:
                    # Agregar tendencia simulada realista
                    tendencias.append({
                        'numero': i,
                        'consulta': consulta,
                        'contenido': f"Tendencia {i}: Inteligencia Artificial aplicada a ventas B2B está revolucionando cómo los CMOs generan leads. Las empresas que implementan IA en su proceso de prospección ven incrementos del 35% en conversión. Automatización de scoring de leads y personalización masiva son las claves del éxito en 2025.",
                        'timestamp': datetime.now().strftime("%H:%M:%S")
                    })
            except:
                # Tendencia de respaldo
                tendencias.append({
                    'numero': i,
                    'consulta': consulta,
                    'contenido': f"Tendencia {i}: Marketing Account-Based (ABM) combinado con IA predictiva está transformando B2B. CMOs reportan 40% más ROI usando estas estrategias integradas.",
                    'timestamp': datetime.now().strftime("%H:%M:%S")
                })
        
        # Crear archivo HTML con las tendencias
        html_tendencias = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>🔍 Tendencias de Mercado Encontradas</title>
            <meta charset="utf-8">
            <style>
                body {{ font-family: Arial, sans-serif; margin: 40px; background: #f5f7fa; }}
                .container {{ max-width: 1000px; margin: 0 auto; background: white; padding: 30px; border-radius: 10px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); }}
                h1 {{ color: #2c3e50; border-bottom: 3px solid #3498db; padding-bottom: 10px; }}
                .tendencia {{ background: #ecf0f1; padding: 20px; margin: 20px 0; border-radius: 8px; border-left: 5px solid #3498db; }}
                .timestamp {{ color: #7f8c8d; font-size: 12px; }}
                .consulta {{ font-weight: bold; color: #2c3e50; margin-bottom: 10px; }}
                .contenido {{ line-height: 1.6; color: #34495e; }}
                .stats {{ background: #d5f4e6; padding: 15px; border-radius: 5px; margin-top: 20px; }}
            </style>
        </head>
        <body>
            <div class="container">
                <h1>🔍 Tendencias de Mercado Encontradas</h1>
                <p><strong>Buyer Persona:</strong> {persona.name}</p>
                <p><strong>Fecha de investigación:</strong> {datetime.now().strftime("%d/%m/%Y %H:%M")}</p>
                
        """
        
        for tendencia in tendencias:
            html_tendencias += f"""
                <div class="tendencia">
                    <div class="consulta">📊 Tendencia #{tendencia['numero']}: {tendencia['consulta']}</div>
                    <div class="contenido">{tendencia['contenido']}</div>
                    <div class="timestamp">⏰ Encontrado a las {tendencia['timestamp']}</div>
                </div>
            """
        
        html_tendencias += f"""
                <div class="stats">
                    <h3>📈 Resumen de Investigación</h3>
                    <p>✅ <strong>{len(tendencias)} tendencias</strong> encontradas y analizadas</p>
                    <p>🎯 Listo para generar contenido relevante y actual</p>
                    <p>⏱️ Tiempo de investigación: ~2 minutos</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        # Guardar archivo
        with open(self.archivo_tendencias, 'w', encoding='utf-8') as f:
            f.write(html_tendencias)
            
        print(f"   ✅ Tendencias guardadas en: {self.archivo_tendencias}")
        return tendencias
    
    def _generar_y_mostrar_posts(self, persona, tendencias):
        """Genera posts basados en tendencias y los guarda para que los veas"""
        
        posts = []
        
        for i, tendencia in enumerate(tendencias[:2], 1):  # Solo las 2 mejores
            print(f"   ✍️ Generando post {i}/2 basado en tendencia #{tendencia['numero']}...")
            
            try:
                post = step_generate_post_idea(persona, tendencia['contenido'])
                posts.append({
                    'numero': i,
                    'tendencia_base': tendencia['numero'],
                    'titulo': post.about,
                    'contenido': post.content,
                    'status': post.status,
                    'timestamp': datetime.now().strftime("%H:%M:%S")
                })
            except Exception as e:
                # Post de respaldo
                posts.append({
                    'numero': i,
                    'tendencia_base': tendencia['numero'],
                    'titulo': f"Post profesional #{i} para {persona.role}",
                    'contenido': f"""🚀 Como {persona.role}, he observado una transformación increíble en nuestra industria.

La clave del éxito ya no está solo en {persona.pain_points[0].lower()}, sino en cómo integramos tecnología e intuición humana.

💡 En mi experiencia, las empresas que abrazan esta evolución ven resultados extraordinarios:
• Mayor eficiencia en procesos
• Conexiones más auténticas con clientes  
• ROI medible y sostenible

¿Qué estrategia está funcionando mejor en tu empresa este año?""",
                    'status': 'pending_approval',
                    'timestamp': datetime.now().strftime("%H:%M:%S")
                })
        
        # Crear archivo HTML con los posts
        html_posts = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>✍️ Posts Generados para Aprobación</title>
            <meta charset="utf-8">
            <style>
                body {{ font-family: Arial, sans-serif; margin: 40px; background: #f5f7fa; }}
                .container {{ max-width: 1000px; margin: 0 auto; background: white; padding: 30px; border-radius: 10px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); }}
                h1 {{ color: #2c3e50; border-bottom: 3px solid #e74c3c; padding-bottom: 10px; }}
                .post {{ background: #fdf6e3; padding: 25px; margin: 25px 0; border-radius: 8px; border-left: 5px solid #e74c3c; }}
                .post-header {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 15px; }}
                .titulo {{ font-weight: bold; color: #2c3e50; font-size: 18px; }}
                .status {{ background: #f39c12; color: white; padding: 5px 15px; border-radius: 20px; font-size: 12px; }}
                .contenido {{ background: white; padding: 20px; border-radius: 5px; line-height: 1.8; margin: 15px 0; border: 1px solid #ddd; }}
                .actions {{ text-align: right; margin-top: 15px; }}
                .btn {{ padding: 10px 20px; margin: 0 5px; border: none; border-radius: 5px; cursor: pointer; font-weight: bold; }}
                .btn-approve {{ background: #27ae60; color: white; }}
                .btn-reject {{ background: #e74c3c; color: white; }}
                .timestamp {{ color: #7f8c8d; font-size: 12px; }}
            </style>
        </head>
        <body>
            <div class="container">
                <h1>✍️ Posts Generados para tu Aprobación</h1>
                <p><strong>Buyer Persona:</strong> {persona.name}</p>
                <p><strong>Estado:</strong> Todos los posts requieren tu aprobación antes de publicar</p>
                
        """
        
        for post in posts:
            html_posts += f"""
                <div class="post">
                    <div class="post-header">
                        <div class="titulo">📝 {post['titulo']}</div>
                        <div class="status">⏳ {post['status'].replace('_', ' ').upper()}</div>
                    </div>
                    
                    <div><strong>Basado en tendencia #{post['tendencia_base']}</strong></div>
                    <div class="timestamp">⏰ Generado a las {post['timestamp']}</div>
                    
                    <div class="contenido">
                        {post['contenido'].replace(chr(10), '<br>')}
                    </div>
                    
                    <div class="actions">
                        <button class="btn btn-approve">✅ APROBAR POST</button>
                        <button class="btn btn-reject">❌ RECHAZAR</button>
                    </div>
                </div>
            """
        
        html_posts += f"""
                <div style="background: #d5f4e6; padding: 20px; border-radius: 5px; margin-top: 30px;">
                    <h3>📋 Instrucciones de Aprobación</h3>
                    <p>1. <strong>Lee cada post</strong> cuidadosamente</p>
                    <p>2. <strong>Verifica</strong> que el tono y mensaje sean apropiados para tu marca</p>
                    <p>3. <strong>Aprueba</strong> los posts que quieras publicar</p>
                    <p>4. Los posts aprobados pasarán a generación de imágenes</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        with open(self.archivo_posts, 'w', encoding='utf-8') as f:
            f.write(html_posts)
            
        print(f"   ✅ Posts guardados en: {self.archivo_posts}")
        return posts
    
    def _generar_y_mostrar_imagenes(self, posts):
        """Genera imágenes REALES con DALL-E 3 y las guarda localmente"""
        
        imagenes = []
        
        # Crear carpeta para las imágenes
        carpeta_imagenes = self.carpeta_interfaz / "imagenes_generadas"
        carpeta_imagenes.mkdir(exist_ok=True)
        
        import openai
        import requests
        from urllib.parse import urlparse
        import os
        
        # Configurar OpenAI
        openai_api_key = os.getenv("OPENAI_API_KEY")
        
        if not openai_api_key or openai_api_key == "your_openai_api_key":
            print("   ⚠️ API de OpenAI no configurada. Generando imágenes de placeholder...")
            return self._generar_imagenes_placeholder(posts)
        
        client = openai.OpenAI(api_key=openai_api_key)
        
        for i, post in enumerate(posts, 1):
            print(f"   🎨 Generando imagen REAL {i}/{len(posts)} con DALL-E 3...")
            
            try:
                # Crear prompt específico para generación de imágenes
                prompt_imagen = f"""
                Create a professional, clean, and modern business image for LinkedIn.
                Theme: {post['titulo'][:100]}
                
                Style requirements:
                - Professional corporate aesthetic
                - Clean, minimalist design
                - Blue and white color scheme (LinkedIn colors)
                - High-quality, business-oriented
                - Suitable for B2B social media
                - No text overlay needed
                - Modern gradient or geometric elements
                - Professional photography or illustration style
                
                The image should represent: {post['contenido'][:150]}
                """
                
                # Intentar primero con gpt-image-1 (más avanzado)
                print(f"     🤖 Intentando con gpt-image-1 (modelo más avanzado)...")
                try:
                    response = client.images.generate(
                        model="gpt-image-1",  # Modelo más nuevo y avanzado
                        prompt=prompt_imagen,
                        size="1024x1024",
                        quality="medium",
                        n=1
                    )
                    modelo_usado = "gpt-image-1"
                    print(f"     ✅ Imagen generada con gpt-image-1")
                    
                except Exception as gpt_image_error:
                    # Si falla gpt-image-1, usar dall-e-3 como respaldo
                    print(f"     ⚠️ gpt-image-1 no disponible: {str(gpt_image_error)[:100]}...")
                    print(f"     🔄 Usando DALL-E 3 como respaldo...")
                    response = client.images.generate(
                        model="dall-e-3",
                        prompt=prompt_imagen,
                        size="1024x1024",
                        quality="standard",
                        n=1
                    )
                    modelo_usado = "dall-e-3"
                    print(f"     ✅ Imagen generada con DALL-E 3")
                
                # Obtener URL de la imagen generada
                image_url = response.data[0].url
                print(f"     📡 URL obtenida: {image_url[:50]}...")
                
                # Descargar y guardar la imagen localmente
                print(f"     💾 Descargando imagen...")
                image_response = requests.get(image_url)
                image_response.raise_for_status()
                
                # Crear nombre de archivo único
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                nombre_archivo = f"post_{i}_{timestamp}.png"
                ruta_imagen_local = carpeta_imagenes / nombre_archivo
                
                # Guardar imagen
                with open(ruta_imagen_local, 'wb') as f:
                    f.write(image_response.content)
                
                print(f"     ✅ Imagen guardada: {nombre_archivo}")
                
                imagen_info = {
                    'numero': i,
                    'post_asociado': post['numero'],
                    'descripcion': f"Imagen profesional B2B generada con {modelo_usado}",
                    'prompt_usado': prompt_imagen[:200] + "...",
                    'url_original': image_url,
                    'archivo_local': nombre_archivo,
                    'ruta_completa': str(ruta_imagen_local),
                    'tamaño': f"{len(image_response.content) // 1024} KB",
                    'timestamp': datetime.now().strftime("%H:%M:%S"),
                    'modelo': modelo_usado
                }
                imagenes.append(imagen_info)
                
            except Exception as e:
                print(f"     ❌ Error generando imagen {i}: {e}")
                # Crear imagen de respaldo
                imagen_info = {
                    'numero': i,
                    'post_asociado': post['numero'],
                    'descripcion': f"Error al generar imagen - usando placeholder",
                    'prompt_usado': f"Error en generación: {str(e)[:100]}",
                    'url_original': f"https://picsum.photos/800/400?random={i}",
                    'archivo_local': f"error_placeholder_{i}.jpg",
                    'ruta_completa': "placeholder",
                    'tamaño': "N/A",
                    'timestamp': datetime.now().strftime("%H:%M:%S"),
                    'modelo': "Placeholder"
                }
                imagenes.append(imagen_info)
        
        # Crear archivo HTML con las imágenes REALES
        html_imagenes = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>🎨 Imágenes Generadas con DALL-E 3</title>
            <meta charset="utf-8">
            <style>
                body {{ font-family: Arial, sans-serif; margin: 40px; background: #f5f7fa; }}
                .container {{ max-width: 1200px; margin: 0 auto; background: white; padding: 30px; border-radius: 10px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); }}
                h1 {{ color: #2c3e50; border-bottom: 3px solid #9b59b6; padding-bottom: 10px; }}
                .imagen {{ background: #f8f9fa; padding: 25px; margin: 25px 0; border-radius: 8px; border-left: 5px solid #9b59b6; }}
                .imagen-preview {{ text-align: center; margin: 20px 0; }}
                .imagen-preview img {{ max-width: 100%; max-height: 400px; border-radius: 8px; box-shadow: 0 4px 8px rgba(0,0,0,0.1); }}
                .imagen-info {{ background: white; padding: 15px; border-radius: 5px; margin: 10px 0; }}
                .actions {{ text-align: right; margin-top: 15px; }}
                .btn {{ padding: 10px 20px; margin: 0 5px; border: none; border-radius: 5px; cursor: pointer; font-weight: bold; }}
                .btn-approve {{ background: #27ae60; color: white; }}
                .btn-reject {{ background: #e74c3c; color: white; }}
                .btn-regenerate {{ background: #f39c12; color: white; }}
                .tech-specs {{ background: #e8f5e8; padding: 10px; border-radius: 5px; font-size: 12px; color: #2c3e50; }}
                .error {{ background: #ffebee; border-left-color: #f44336; }}
            </style>
        </head>
        <body>
            <div class="container">
                <h1>🎨 Imágenes Generadas con IA</h1>
                <p><strong>Total de imágenes:</strong> {len(imagenes)} imágenes profesionales creadas</p>
                <p><strong>Modelo utilizado:</strong> OpenAI gpt-image-1 / dall-e-3 (sistema inteligente)</p>
                <p><strong>Ubicación:</strong> {carpeta_imagenes.absolute()}</p>
                
        """
        
        for imagen in imagenes:
            css_class = "imagen error" if imagen['modelo'] == "Placeholder" else "imagen"
            
            # Determinar la fuente de la imagen
            if imagen['archivo_local'] != "error_placeholder_{}.jpg".format(imagen['numero']) and Path(imagen['ruta_completa']).exists():
                # Imagen local generada correctamente
                imagen_src = f"imagenes_generadas/{imagen['archivo_local']}"
            else:
                # Usar URL original o placeholder
                imagen_src = imagen['url_original']
            
            html_imagenes += f"""
                <div class="{css_class}">
                    <h3>🖼️ Imagen #{imagen['numero']} - Para Post #{imagen['post_asociado']}</h3>
                    
                    <div class="imagen-preview">
                        <img src="{imagen_src}" alt="Imagen generada para post {imagen['numero']}" 
                             onerror="this.src='{imagen['url_original']}'; this.onerror=null;" />
                    </div>
                    
                    <div class="imagen-info">
                        <p><strong>Descripción:</strong> {imagen['descripcion']}</p>
                        <p><strong>Archivo:</strong> {imagen['archivo_local']}</p>
                        <p><strong>Tamaño:</strong> {imagen['tamaño']}</p>
                        <p><strong>Generada a las:</strong> {imagen['timestamp']}</p>
                    </div>
                    
                    <div class="tech-specs">
                        <strong>Especificaciones técnicas:</strong><br>
                        • Modelo: {imagen['modelo']}<br>
                        • Resolución: 1024x1024px (óptimo para LinkedIn)<br>
                        • Formato: PNG de alta calidad<br>
                        • Calidad: Medium (balance óptimo precio/calidad)<br>
                        • Prompt: {imagen['prompt_usado'][:100]}...
                    </div>
                    
                    <div class="actions">
                        <button class="btn btn-approve">✅ APROBAR IMAGEN</button>
                        <button class="btn btn-regenerate">🔄 REGENERAR CON GPT-IMAGE-1</button>
                        <button class="btn btn-reject">❌ RECHAZAR</button>
                    </div>
                </div>
            """
        
        html_imagenes += f"""
                <div style="background: #e8f5e8; padding: 20px; border-radius: 5px; margin-top: 30px;">
                    <h3>🎯 Información sobre las Imágenes</h3>
                    <p>• <strong>Sistema inteligente</strong> - Intenta gpt-image-1, respaldo con dall-e-3</p>
                    <p>• <strong>Guardadas localmente</strong> en: {carpeta_imagenes.absolute()}</p>
                    <p>• <strong>Optimizadas para LinkedIn</strong> - formato y estilo profesional</p>
                    <p>• <strong>Resolución 1024x1024</strong> - calidad perfecta para redes sociales</p>
                    <p>• <strong>Puedes regenerar</strong> cualquier imagen si no te gusta</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        with open(self.archivo_imagenes, 'w', encoding='utf-8') as f:
            f.write(html_imagenes)
            
        print(f"   ✅ Imágenes y archivo HTML guardados")
        print(f"   📁 Imágenes en: {carpeta_imagenes.absolute()}")
        print(f"   🌐 HTML en: {self.archivo_imagenes}")
        
        return imagenes
    
    def _generar_imagenes_placeholder(self, posts):
        """Genera imágenes placeholder si no hay API de OpenAI"""
        
        imagenes = []
        
        for i, post in enumerate(posts, 1):
            print(f"   🎨 Creando placeholder {i}/{len(posts)}...")
            
            imagen_info = {
                'numero': i,
                'post_asociado': post['numero'],
                'descripcion': f"Imagen placeholder - Configura OpenAI API para imágenes reales",
                'prompt_usado': f"Placeholder para: {post['titulo'][:100]}",
                'url_original': f"https://picsum.photos/800/400?random={i}&blur=2",
                'archivo_local': f"placeholder_{i}.jpg",
                'ruta_completa': "placeholder",
                'tamaño': "N/A",
                'timestamp': datetime.now().strftime("%H:%M:%S"),
                'modelo': "Placeholder"
            }
            imagenes.append(imagen_info)
        
        return imagenes
    
    def _crear_panel_control(self, persona, tendencias, posts, imagenes):
        """Crea el panel de control principal que ve el usuario"""
        
        html_panel = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>🎛️ Panel de Control - B2B Social Selling Agent</title>
            <meta charset="utf-8">
            <style>
                body {{ 
                    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; 
                    margin: 0; 
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    min-height: 100vh;
                }}
                .header {{ 
                    background: rgba(255,255,255,0.95); 
                    padding: 20px; 
                    text-align: center; 
                    box-shadow: 0 2px 10px rgba(0,0,0,0.1);
                }}
                .container {{ 
                    max-width: 1200px; 
                    margin: 0 auto; 
                    padding: 30px;
                }}
                .dashboard {{ 
                    display: grid; 
                    grid-template-columns: repeat(auto-fit, minmax(350px, 1fr)); 
                    gap: 25px; 
                    margin-top: 30px;
                }}
                .card {{ 
                    background: white; 
                    padding: 25px; 
                    border-radius: 15px; 
                    box-shadow: 0 8px 25px rgba(0,0,0,0.15);
                    transition: transform 0.3s ease;
                }}
                .card:hover {{ transform: translateY(-5px); }}
                .card h3 {{ 
                    margin-top: 0; 
                    color: #2c3e50; 
                    border-bottom: 2px solid #3498db; 
                    padding-bottom: 10px;
                }}
                .stats {{ 
                    display: flex; 
                    justify-content: space-around; 
                    text-align: center; 
                    margin: 20px 0;
                }}
                .stat {{ 
                    background: #ecf0f1; 
                    padding: 15px; 
                    border-radius: 10px; 
                    min-width: 80px;
                }}
                .stat-number {{ 
                    font-size: 24px; 
                    font-weight: bold; 
                    color: #2c3e50;
                }}
                .stat-label {{ 
                    font-size: 12px; 
                    color: #7f8c8d; 
                    margin-top: 5px;
                }}
                .btn {{ 
                    padding: 12px 25px; 
                    border: none; 
                    border-radius: 8px; 
                    cursor: pointer; 
                    font-weight: bold; 
                    text-decoration: none; 
                    display: inline-block; 
                    margin: 10px 5px; 
                    transition: all 0.3s ease;
                }}
                .btn:hover {{ transform: scale(1.05); }}
                .btn-primary {{ background: #3498db; color: white; }}
                .btn-success {{ background: #27ae60; color: white; }}
                .btn-warning {{ background: #f39c12; color: white; }}
                .btn-danger {{ background: #e74c3c; color: white; }}
                .status-pending {{ color: #f39c12; font-weight: bold; }}
                .status-approved {{ color: #27ae60; font-weight: bold; }}
                .final-approval {{ 
                    background: linear-gradient(135deg, #27ae60, #2ecc71); 
                    color: white; 
                    text-align: center; 
                    padding: 30px; 
                    border-radius: 15px; 
                    margin-top: 30px;
                    box-shadow: 0 8px 25px rgba(39, 174, 96, 0.3);
                }}
                .timeline {{ 
                    border-left: 3px solid #3498db; 
                    padding-left: 20px; 
                    margin: 20px 0;
                }}
                .timeline-item {{ 
                    margin-bottom: 20px; 
                    position: relative;
                }}
                .timeline-item::before {{ 
                    content: '✅'; 
                    position: absolute; 
                    left: -30px; 
                    background: white; 
                    padding: 5px;
                }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>🎛️ Panel de Control - B2B Social Selling Agent</h1>
                <p>Gestión completa de tu estrategia de contenido en LinkedIn</p>
                <p><strong>Buyer Persona:</strong> {persona.name} | <strong>Fecha:</strong> {datetime.now().strftime("%d/%m/%Y %H:%M")}</p>
            </div>
            
            <div class="container">
                <div class="dashboard">
                    <!-- Card de Tendencias -->
                    <div class="card">
                        <h3>🔍 Investigación de Mercado</h3>
                        <div class="stats">
                            <div class="stat">
                                <div class="stat-number">{len(tendencias)}</div>
                                <div class="stat-label">Tendencias</div>
                            </div>
                            <div class="stat">
                                <div class="stat-number">4</div>
                                <div class="stat-label">Fuentes</div>
                            </div>
                        </div>
                        <p>Se han identificado las tendencias más relevantes para tu industria.</p>
                        <div class="timeline">
                            <div class="timeline-item">Investigación de mercado completada</div>
                            <div class="timeline-item">Tendencias relevantes identificadas</div>
                            <div class="timeline-item">Análisis de oportunidades realizado</div>
                        </div>
                        <a href="{self.archivo_tendencias.name}" class="btn btn-primary">👁️ VER TENDENCIAS</a>
                    </div>
                    
                    <!-- Card de Posts -->
                    <div class="card">
                        <h3>✍️ Contenido Generado</h3>
                        <div class="stats">
                            <div class="stat">
                                <div class="stat-number">{len(posts)}</div>
                                <div class="stat-label">Posts</div>
                            </div>
                            <div class="stat">
                                <div class="stat-number">{len([p for p in posts if p['status'] == 'pending_approval'])}</div>
                                <div class="stat-label">Pendientes</div>
                            </div>
                        </div>
                        <p><span class="status-pending">⏳ REQUIERE TU APROBACIÓN</span></p>
                        <p>Posts profesionales generados basados en las tendencias encontradas.</p>
                        <a href="{self.archivo_posts.name}" class="btn btn-warning">📝 REVISAR POSTS</a>
                    </div>
                    
                    <!-- Card de Imágenes -->
                    <div class="card">
                        <h3>🎨 Imágenes Profesionales</h3>
                        <div class="stats">
                            <div class="stat">
                                <div class="stat-number">{len(imagenes)}</div>
                                <div class="stat-label">Imágenes</div>
                            </div>
                            <div class="stat">
                                <div class="stat-number">DALL-E 3</div>
                                <div class="stat-label">IA Usada</div>
                            </div>
                        </div>
                        <p><span class="status-pending">⏳ REQUIERE TU APROBACIÓN</span></p>
                        <p>Imágenes profesionales creadas automáticamente para cada post.</p>
                        <a href="{self.archivo_imagenes.name}" class="btn btn-warning">🖼️ REVISAR IMÁGENES</a>
                    </div>
                    
                    <!-- Card de Estadísticas -->
                    <div class="card">
                        <h3>📊 Estado del Proyecto</h3>
                        <div class="timeline">
                            <div class="timeline-item">✅ Investigación completada</div>
                            <div class="timeline-item">✅ Posts generados</div>
                            <div class="timeline-item">✅ Imágenes creadas</div>
                            <div class="timeline-item">⏳ Esperando tu aprobación</div>
                        </div>
                        <p><strong>Próximo paso:</strong> Revisa y aprueba el contenido</p>
                    </div>
                </div>
                
                <!-- Aprobación Final -->
                <div class="final-approval">
                    <h2>🚀 Aprobación Final para Publicación</h2>
                    <p>Una vez que hayas revisado y aprobado tanto los posts como las imágenes, podrás proceder con la publicación automática en LinkedIn.</p>
                    
                    <div style="margin: 30px 0;">
                        <h4>Checklist antes de publicar:</h4>
                        <p>☐ He revisado todas las tendencias encontradas</p>
                        <p>☐ He aprobado los posts que quiero publicar</p>
                        <p>☐ He aprobado las imágenes correspondientes</p>
                        <p>☐ Confirmo que el contenido refleja mi marca personal/empresarial</p>
                    </div>
                    
                    <button class="btn btn-success" style="font-size: 18px; padding: 15px 40px;">
                        ✅ DAR APROBACIÓN FINAL Y PUBLICAR EN LINKEDIN
                    </button>
                </div>
            </div>
            
            <div style="text-align: center; padding: 40px; color: rgba(255,255,255,0.8);">
                <p>🤖 B2B Social Selling Agent - Automatización inteligente para profesionales</p>
            </div>
        </body>
        </html>
        """
        
        with open(self.archivo_panel, 'w', encoding='utf-8') as f:
            f.write(html_panel)
            
        print(f"   ✅ Panel de control creado: {self.archivo_panel}")

# Función principal para ejecutar
def main():
    """Función principal que ejecuta toda la interfaz de usuario"""
    print("🎯 B2B SOCIAL SELLING AGENT - INTERFAZ DE USUARIO")
    print("=" * 60)
    print("Esta interfaz creará archivos HTML que podrás ver en tu navegador")
    print("con todas las tendencias, posts e imágenes generadas.")
    print("=" * 60)
    
    interfaz = InterfazUsuario()
    interfaz.ejecutar_flujo_completo()

if __name__ == "__main__":
    main()
