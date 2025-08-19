"""
Agente Social Selling B2B para equipos de ventas
Automatiza la prospección y generación de contenido en LinkedIn
"""

from pydantic import BaseModel, Field
import logging
import time
import os
import smtplib
from email.mime.text import MIMEText
from dotenv import load_dotenv
try:
    import schedule
except ImportError:
    schedule = None


# Cargar variables de entorno desde .env
load_dotenv()


# Configuración avanzada de logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger("b2b_social_selling_agent")

# --- Extensible Service Classes ---

class MemoryService:
    def __init__(self, db_path="data/lancedb"):
        import lancedb
        import openai

        self.db_path = db_path
        self.client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        
        # Conectar a la base de datos
        self.db = lancedb.connect(db_path)
        self.table = self._get_or_create_table()

    def _get_embedding(self, text: str) -> list[float]:
        """Genera un embedding para un texto dado."""
        response = self.client.embeddings.create(
            input=text,
            model="text-embedding-3-small"
        )
        return response.data[0].embedding

    def _get_or_create_table(self):
        """Obtiene la tabla de memoria o la crea si no existe."""
        table_name = "posts_memory"
        try:
            table = self.db.open_table(table_name)
            logger.info(f"Tabla de memoria '{table_name}' abierta exitosamente.")
            return table
        except FileNotFoundError:
            logger.info(f"Tabla '{table_name}' no encontrada. Creando una nueva...")
            
            # Para crear la tabla, necesitamos un dato inicial con su vector
            initial_post_content = "Este es un post inicial para configurar la memoria del agente."
            initial_embedding = self._get_embedding(initial_post_content)
            
            initial_data = [{
                "vector": initial_embedding,
                "text": initial_post_content,
                "persona_role": "system",
                "timestamp": time.time()
            }]
            
            return self.db.create_table(table_name, data=initial_data)

    def remember_post(self, post: 'Post', persona: 'BuyerPersona'):
        """Añade un post a la memoria."""
        embedding = self._get_embedding(post.content)
        data = {
            "vector": embedding,
            "text": post.content,
            "persona_role": persona.role,
            "timestamp": time.time()
        }
        self.table.add([data])
        logger.info(f"Post para '{persona.role}' recordado en la memoria.")

    def is_topic_repeated(self, topic: str, threshold=0.15) -> bool:
        """Verifica si un tema es semánticamente similar a posts anteriores."""
        if not topic:
            return False
            
        query_vector = self._get_embedding(topic)
        
        # Buscar los posts más cercanos semánticamente
        results = self.table.search(query_vector).limit(1).to_pydantic()
        
        if not results:
            return False

        # La distancia en LanceDB es L2 al cuadrado. Un valor bajo significa alta similitud.
        distance = results[0].get('_distance', 1.0)
        
        logger.info(f"Análisis de repetición de tema. Tema: '{topic}'. Distancia al más cercano: {distance:.4f}. Umbral: {threshold}")

        if distance < threshold:
            logger.warning(f"Tema '{topic}' detectado como potencialmente repetido. Distancia: {distance:.4f}")
            return True
        
        return False


class GoogleSheetsService:
    def __init__(self, credentials_path="credentials.json", token_path="token.json"):
        from google.auth.transport.requests import Request
        from google.oauth2.credentials import Credentials
        from google_auth_oauthlib.flow import InstalledAppFlow
        from googleapiclient.discovery import build

        self.spreadsheet_id = os.getenv("GOOGLE_SHEET_ID")
        if not self.spreadsheet_id:
            logger.warning("No se encontró GOOGLE_SHEET_ID en .env. El servicio de Google Sheets no funcionará.")
            self.creds = None
            self.service = None
            return

        self.creds = None
        if os.path.exists(token_path):
            self.creds = Credentials.from_authorized_user_file(token_path, ["https://www.googleapis.com/auth/spreadsheets"])
        
        if not self.creds or not self.creds.valid:
            if self.creds and self.creds.expired and self.creds.refresh_token:
                self.creds.refresh(Request())
            else:
                if not os.path.exists(credentials_path):
                    logger.error(f"Error: El archivo '{credentials_path}' no se encuentra. Por favor, descárgalo desde Google Cloud Console.")
                    self.service = None
                    return
                flow = InstalledAppFlow.from_client_secrets_file(
                    credentials_path, ["https://www.googleapis.com/auth/spreadsheets"])
                self.creds = flow.run_local_server(port=0)
            
            with open(token_path, 'w') as token:
                token.write(self.creds.to_json())
        
        self.service = build('sheets', 'v4', credentials=self.creds)

    def save_post(self, post: 'Post') -> bool:
        if not self.service:
            logger.error("El servicio de Google Sheets no está inicializado. No se puede guardar el post.")
            return False
            
        try:
            from datetime import datetime
            
            # Asegurarse de que la hoja 'posts' exista
            sheet_metadata = self.service.spreadsheets().get(spreadsheetId=self.spreadsheet_id).execute()
            sheets = sheet_metadata.get('sheets', '')
            sheet_titles = [s['properties']['title'] for s in sheets]
            if 'posts' not in sheet_titles:
                self.service.spreadsheets().batchUpdate(
                    spreadsheetId=self.spreadsheet_id,
                    body={'requests': [{'addSheet': {'properties': {'title': 'posts'}}}]}
                ).execute()
                # Añadir cabeceras a la nueva hoja
                header = [["Fecha", "Estado", "Sobre", "Contenido", "URL de Imagen"]]
                self.service.spreadsheets().values().append(
                    spreadsheetId=self.spreadsheet_id,
                    range='posts!A1',
                    valueInputOption='USER_ENTERED',
                    body={'values': header}
                ).execute()


            # Preparar la fila para insertar
            row = [
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                post.status,
                post.about,
                post.content,
                post.image_url
            ]
            
            # Insertar la fila en la hoja
            self.service.spreadsheets().values().append(
                spreadsheetId=self.spreadsheet_id,
                range='posts!A2',  # Empezar a añadir desde la segunda fila
                valueInputOption='USER_ENTERED',
                insertDataOption='INSERT_ROWS',
                body={'values': [row]}
            ).execute()
            
            logger.info(f"Post '{post.about}' guardado exitosamente en Google Sheet ID: {self.spreadsheet_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error al guardar el post en Google Sheets: {e}")
            return False

class LinkedInService:
    def __init__(self):
        self.access_token = os.getenv("LINKEDIN_ACCESS_TOKEN")
        self.author_urn = os.getenv("LINKEDIN_AUTHOR_URN")
        
        if not self.access_token:
            logger.warning("No se encontró LINKEDIN_ACCESS_TOKEN en .env. Las publicaciones en LinkedIn no funcionarán.")
        if not self.author_urn:
            logger.warning("No se encontró LINKEDIN_AUTHOR_URN en .env. Las publicaciones en LinkedIn no funcionarán.")

    def publish_post(self, post: 'Post') -> bool:
        if not self.access_token or not self.author_urn:
            logger.error("Faltan credenciales de LinkedIn. No se puede publicar el post.")
            return False

        # HITL: Solo publicar si el post ha sido aprobado manualmente
        if post.status != "approved":
            logger.info(f"Post '{post.about}' no está aprobado. Saltando publicación en LinkedIn.")
            return True  # No es un error, simplemente no está listo para publicar

        try:
            import requests
            
            headers = {
                "Authorization": f"Bearer {self.access_token}",
                "X-Restli-Protocol-Version": "2.0.0",
                "Content-Type": "application/json"
            }
            
            # Construir el payload para UGC v2
            payload = {
                "author": self.author_urn,
                "lifecycleState": "PUBLISHED",
                "specificContent": {
                    "com.linkedin.ugc.ShareContent": {
                        "shareCommentary": {"text": post.content},
                        "shareMediaCategory": "NONE"
                    }
                },
                "visibility": {"com.linkedin.ugc.MemberNetworkVisibility": "PUBLIC"}
            }
            
            # Si hay una imagen, añadirla al post
            if post.image_url:
                payload["specificContent"]["com.linkedin.ugc.ShareContent"]["shareMediaCategory"] = "IMAGE"
                payload["specificContent"]["com.linkedin.ugc.ShareContent"]["media"] = [{
                    "status": "READY",
                    "description": {"text": post.image},
                    "media": post.image_url,
                    "title": {"text": post.about}
                }]
            
            response = requests.post(
                "https://api.linkedin.com/v2/ugcPosts",
                headers=headers,
                json=payload
            )
            
            if response.status_code in [200, 201]:
                post.status = "published"
                response_data = response.json()
                post_id = response_data.get("id", "unknown")
                logger.info(f"Post publicado exitosamente en LinkedIn. ID: {post_id}")
                return True
            else:
                logger.error(f"Error al publicar en LinkedIn. Status: {response.status_code}")
                logger.error(f"Response: {response.text}")
                return False
                
        except Exception as e:
            logger.error(f"Error inesperado al publicar en LinkedIn: {e}")
            return False

class NotificationService:
    def __init__(self):
        self.smtp_server = os.getenv("SMTP_SERVER")
        self.smtp_port = int(os.getenv("SMTP_PORT", "587"))
        self.smtp_user = os.getenv("SMTP_USER")
        self.smtp_password = os.getenv("SMTP_PASSWORD")
        self.notify_email = os.getenv("NOTIFY_EMAIL")
    def send_error_notification(self, errors):
        if not (self.smtp_server and self.smtp_user and self.smtp_password and self.notify_email):
            logger.warning("No SMTP/email settings found. Skipping error notification.")
            return
        subject = "[Social Selling Agent] Errores detectados"
        body = "Se han detectado los siguientes errores:\n\n" + "\n".join(errors)
        msg = MIMEText(body)
        msg["Subject"] = subject
        msg["From"] = self.smtp_user
        msg["To"] = self.notify_email
        try:
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.smtp_user, self.smtp_password)
                server.sendmail(self.smtp_user, [self.notify_email], msg.as_string())
            logger.info(f"Notificación de errores enviada a {self.notify_email}")
        except Exception as e:
            logger.error(f"Error enviando notificación de errores: {e}")

# --- Extension Points ---
# Para agregar nuevas integraciones, crea una clase de servicio y pásala como argumento a main()

# Estructuras de datos clave

# Perfil Ideal de Prospecto (Buyer Persona)
class BuyerPersona(BaseModel):
    name: str
    role: str
    industry: str
    pain_points: list[str] = Field(default_factory=list)
    goals: list[str] = Field(default_factory=list)

class Post(BaseModel):
    about: str
    # Renombrado de 'copy' a 'content' para evitar sombrear BaseModel.copy()
    content: str = Field(alias="copy")
    image: str
    image_url: str = ""
    publish_date: str = ""
    status: str = "pending_approval"  # HITL: Posts requieren aprobación humana por defecto

    # Compatibilidad retroactiva: permitir acceder como post.copy
    @property
    def copy(self) -> str:  # type: ignore
        return self.content

class AgentProcessState(BaseModel):
    buyer_personas: list[BuyerPersona] = Field(default_factory=list)
    posts: list[Post] = Field(default_factory=list)
    published_posts: list[Post] = Field(default_factory=list)
    errors: list[str] = Field(default_factory=list)
    metrics: dict = Field(default_factory=dict)


def step_generate_post_idea(persona: BuyerPersona, trend: str) -> Post:
    import openai
    from datetime import datetime

    logger.info("Generando idea de post con LLM y tendencia investigada...")

    # Cargar la clave de API de OpenAI desde el entorno
    openai_api_key = os.getenv("OPENAI_API_KEY")
    if not openai_api_key or openai_api_key == "your_openai_api_key":
        logger.warning("No se encontró la clave de API de OpenAI. Se usará una idea de post simulada.")
        return Post(
            about=f"Idea simulada para {persona.role}",
            copy="Este es un contenido de post simulado porque la API de OpenAI no está configurada.",  # Usar 'copy'
            image="simulación"
        )

    client = openai.OpenAI(api_key=openai_api_key)

    # Prompt mejorado que incluye la tendencia
    prompt = f"""
    Actúa como un experto en marketing B2B y Social Selling para LinkedIn.
    Tu tarea es crear un post corto, profesional y atractivo para el siguiente perfil:

    - Rol: {persona.role}
    - Industria: {persona.industry}
    - Puntos de dolor: {', '.join(persona.pain_points)}
    - Metas: {', '.join(persona.goals)}

    Incorpora la siguiente tendencia de mercado de forma natural y relevante en el post:
    - Tendencia: "{trend}"

    El post debe ser conciso (menos de 150 palabras), usar emojis de forma profesional para mejorar la legibilidad y terminar con una pregunta abierta para fomentar la interacción.
    No incluyas hashtags.
    """

    try:
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": "Eres un experto en marketing B2B para LinkedIn."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=250,
        )
        
        post_content = response.choices[0].message.content.strip()
        
        timestamp = datetime.now().strftime("%H:%M")
        
        return Post(
            about=f"Post para {persona.role} en {persona.industry} [{timestamp}]",
            copy=post_content,  # Usar el alias 'copy' en lugar de 'content'
            image=f"Una imagen profesional sobre '{trend}' para un {persona.role}."
        )

    except Exception as e:
        logger.error(f"Error al generar idea de post con OpenAI: {e}")
        # Devolvemos un post de fallback en caso de error
        return Post(
            about=f"Fallback para {persona.role}",
            copy=f"Contenido de fallback: ¿Cómo puede tu rol de {persona.role} en {persona.industry} aprovechar las nuevas tecnologías para superar los desafíos actuales?",  # Usar 'copy'
            image="fallback_image"
        )

def step_research_trends(persona: BuyerPersona) -> str:
    from firecrawl import FirecrawlApp
    import asyncio

    logger.info(f"Investigando tendencias y temas relevantes para {persona.name}...")
    
    # Cargar la clave de API de FireCrawl desde el entorno
    firecrawl_api_key = os.getenv("FIRECRAWL_API_KEY")
    if not firecrawl_api_key or firecrawl_api_key == "your_firecrawl_api_key":
        logger.warning("No se encontró la clave de API de FireCrawl. Se devolverá una tendencia simulada.")
        return "Tendencia simulada: La importancia de la IA en la personalización de ventas B2B."

    app = FirecrawlApp(api_key=firecrawl_api_key)
    
    # Crear una consulta de búsqueda específica
    query = f"últimas tendencias de marketing para {persona.role} en la industria {persona.industry} 2025"
    
    try:
        # Realizar la búsqueda (sin page_options que ya no es soportado)
        search_results = app.search(query)
        
        # Extraer la información relevante del primer resultado
        # FireCrawl ahora retorna un objeto SearchResponse con una propiedad data
        if hasattr(search_results, 'data') and search_results.data and len(search_results.data) > 0:
            first_result = search_results.data[0]
            if first_result.get('markdown'):
                # Usamos un resumen del contenido como la "tendencia"
                summary = first_result['markdown'][:400] + "..." # Acortamos para brevedad
                trend = f"Tendencia encontrada: {summary}"
                logger.info(f"Tendencia extraída para {persona.name}: {trend}")
                return trend
        
        logger.warning(f"La búsqueda de tendencias para '{query}' no arrojó resultados con contenido.")
        return "No se encontraron tendencias específicas."
            
    except Exception as e:
        logger.error(f"Error durante la búsqueda de tendencias para {persona.name}: {e}")
        return "Error al buscar tendencias."


def step_generate_image(post: Post) -> str:
    import openai

    logger.info(f"Generando imagen con DALL-E 3 para el post: {post.image}")

    # Cargar la clave de API de OpenAI desde el entorno
    openai_api_key = os.getenv("OPENAI_API_KEY")
    if not openai_api_key or openai_api_key == "your_openai_api_key":
        logger.warning("No se encontró la clave de API de OpenAI. Se usará una imagen de marcador de posición.")
        return f"https://fakeimg.pl/1024x1024/?text={post.image.replace(' ', '+')}"

    client = openai.OpenAI(api_key=openai_api_key)
    
    try:
        response = client.images.generate(
            model="dall-e-3",
            prompt=post.image,  # El 'image' del post es nuestro prompt para DALL-E
            n=1,
            size="1024x1024",
            quality="standard",
        )
        
        image_url = response.data[0].url
        logger.info(f"Imagen generada exitosamente: {image_url}")
        return image_url

    except Exception as e:
        logger.error(f"Error al generar imagen con DALL-E 3: {e}")
        # Devolvemos una imagen de fallback en caso de error
        return f"https://fakeimg.pl/1024x1024/?text=Error+Generando+Imagen"


def step_save_to_sheets(state: AgentProcessState, post: Post, sheets_service: GoogleSheetsService) -> bool:
    saved = sheets_service.save_post(post)
    state.posts.append(post)
    return saved


def step_publish_on_linkedin(state: AgentProcessState, post: Post, linkedin_service: LinkedInService) -> bool:
    published = linkedin_service.publish_post(post)
    state.published_posts.append(post)
    return published



def get_buyer_persona():
    return BuyerPersona(
        name="CMO de SaaS B2B",
        role="Chief Marketing Officer",
        industry="SaaS B2B",
        pain_points=["generar leads de calidad", "reducir el ciclo de ventas", "demostrar ROI de marketing"],
        goals=["escalar ventas", "automatizar prospección", "mejorar conversión"]
    )


def process_buyer_persona(state: AgentProcessState, persona: BuyerPersona, sheets_service: GoogleSheetsService, linkedin_service: LinkedInService, memory_service: MemoryService):
    logger.info(f"Orquestando workflow para el Buyer Persona: {persona.name} ({persona.role} en {persona.industry})")
    post = None
    trend = ""
    image_url = ""
    saved = False
    published = False

    try:
        # Step 1: Research trends (moved up)
        try:
            trend = step_research_trends(persona)
            # Verificar si el tema ya ha sido tratado recientemente
            if memory_service.is_topic_repeated(trend):
                logger.warning(f"El tema '{trend[:50]}...' es repetido. Saltando este ciclo para {persona.name}.")
                return # Salta al siguiente buyer persona
        except Exception as e:
            error_msg = f"Error investigando tendencias para {persona.name}: {e}"
            logger.error(error_msg)
            state.errors.append(error_msg)
            trend = "No se pudo obtener la tendencia. Usando contenido genérico." # Fallback trend

        # Step 2: Generate post idea (now uses trend)
        try:
            post = step_generate_post_idea(persona, trend)
        except Exception as e:
            error_msg = f"Error generando idea de post para {persona.name}: {e}"
            logger.error(error_msg)
            state.errors.append(error_msg)
            return

        # Step 3: Generate image
        try:
            image_url = step_generate_image(post)
            post.image_url = image_url
        except Exception as e:
            error_msg = f"Error generando imagen para {persona.name}: {e}"
            logger.error(error_msg)
            state.errors.append(error_msg)
            post.image_url = ""

        # Step 4: Save to Sheets & Memory
        try:
            saved = step_save_to_sheets(state, post, sheets_service)
            if saved:
                memory_service.remember_post(post, persona) # Guardar en memoria solo si se guardó en Sheets
        except Exception as e:
            error_msg = f"Error guardando en Sheets o memoria para {persona.name}: {e}"
            logger.error(error_msg)
            state.errors.append(error_msg)
            saved = False

        # Step 5: Publish on LinkedIn (solo si está aprobado)
        try:
            published = step_publish_on_linkedin(state, post, linkedin_service)
            if not published and post.status == "pending_approval":
                logger.info(f"Post para {persona.name} guardado para revisión humana. Cambia el estado a 'approved' en Google Sheets para publicar.")
        except Exception as e:
            error_msg = f"Error publicando en LinkedIn para {persona.name}: {e}"
            logger.error(error_msg)
            state.errors.append(error_msg)
            published = False

        if post:
            logger.info(f"Post generado: {post.about}")
            logger.info(f"Contenido: {post.content}")
            logger.info(f"Imagen: {post.image_url}")
            logger.info(f"Tendencia investigada: {trend}")
            logger.info(f"Guardado en Sheets: {saved}")
            logger.info(f"Publicado en LinkedIn: {published}")

    except Exception as e:
        error_msg = f"Error inesperado procesando Buyer Persona {persona.name}: {e}"
        logger.error(error_msg)
        state.errors.append(error_msg)

def get_buyer_personas():
    # Ejemplo: lista de Buyer Personas
    return [
        BuyerPersona(
            name="CMO de SaaS B2B",
            role="Chief Marketing Officer",
            industry="SaaS B2B",
            pain_points=["generar leads de calidad", "reducir el ciclo de ventas", "demostrar ROI de marketing"],
            goals=["escalar ventas", "automatizar prospección", "mejorar conversión"]
        ),
        BuyerPersona(
            name="VP de Ventas de Fintech",
            role="VP of Sales",
            industry="Fintech",
            pain_points=["penetrar nuevos mercados", "cumplir objetivos trimestrales"],
            goals=["expandir operaciones", "aumentar cuota de mercado"]
        ),
        BuyerPersona(
            name="Director de Marketing Industrial",
            role="Marketing Director",
            industry="Industrial",
            pain_points=["digitalizar procesos", "generar demanda"],
            goals=["mejorar posicionamiento", "automatizar campañas"]
        )
    ]

def main(sheets_service=None, linkedin_service=None, notification_service=None, memory_service=None):
    logger.info("Iniciando agente de Social Selling B2B...")
    state = AgentProcessState()
    state.buyer_personas = get_buyer_personas()
    sheets_service = sheets_service or GoogleSheetsService()
    linkedin_service = linkedin_service or LinkedInService()
    notification_service = notification_service or NotificationService()
    memory_service = memory_service or MemoryService() # Inicializar servicio de memoria
    for persona in state.buyer_personas:
        process_buyer_persona(state, persona, sheets_service, linkedin_service, memory_service)
    # Métricas básicas
    state.metrics["posts_generados"] = len(state.posts)
    state.metrics["posts_publicados"] = len(state.published_posts)
    state.metrics["errores"] = len(state.errors)
    logger.info(f"Total posts generados: {state.metrics['posts_generados']}")
    logger.info(f"Total posts publicados: {state.metrics['posts_publicados']}")
    logger.info(f"Total errores: {state.metrics['errores']}")
    if state.errors:
        logger.error("Errores detectados durante la ejecución:")
        for err in state.errors:
            logger.error(err)
        notification_service.send_error_notification(state.errors)

if __name__ == "__main__":
    interval = int(os.getenv("SCHEDULING_INTERVAL_MINUTES", "1"))
    sheets_service = GoogleSheetsService()
    linkedin_service = LinkedInService()
    notification_service = NotificationService()
    memory_service = MemoryService() # Instanciar el servicio de memoria
    if schedule is None:
        logger.warning("La librería 'schedule' no está instalada. Ejecutando una sola vez.")
        main(sheets_service, linkedin_service, notification_service, memory_service)
    else:
        logger.info(f"Iniciando agente con automatización de scheduling cada {interval} minutos...")
        schedule.every(interval).minutes.do(lambda: main(sheets_service, linkedin_service, notification_service, memory_service))
        while True:
            schedule.run_pending()
            time.sleep(1)
