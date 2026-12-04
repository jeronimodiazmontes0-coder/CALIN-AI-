import os
import litellm # type: ignore
import random
from dotenv import load_dotenv
from openai_module import openai_key_manager, get_openai_api_key

load_dotenv()

# ==========================================
# 1. CONFIGURACIÓN DE PROVEEDORES (Tu Plan de 10 APIs)
# ==========================================
# Elige tu proveedor principal y opcionalmente un fallback local.
Groq_key = os.getenv("GROQ_API_KEY")

model_list = [
    {
        "model_name": "gpt-4o-mini",
        "litellm_params": {
            "model": "openai/gpt-4o-mini",
            "api_key": get_openai_api_key(),
        },
    },
    {
        "model_name": "calin-mistral",
        "litellm_params": {
            "model": "mistral/mistral-small-latest",
            "api_key": os.getenv("MISTRAL_API_KEY"),
        },
    }
]

# ==========================================
# 2. CAPA DE SENTIMIENTOS Y CONOCIMIENTO
# ==========================================
def analizar_sentimiento(texto):
    # Lógica simple: si hay palabras clave, ajusta el tono
    palabras_tristes = ["ayuda", "mal", "error", "triste"]
    if any(word in texto.lower() for word in palabras_tristes):
        return "Empático y Relevante"
    return "Profesional y Directo"

def capa_de_conocimiento(pregunta):
    # Aquí simulas la búsqueda en tu Base de Datos
    # En el futuro, aquí conectarías con ChromaDB o un PDF
    return "Información extraída de la base de datos de Zelin: [Dato A, Dato B]"

# ==========================================
# 3. PROMPT GENERATOR (Tu IA Maestra)
# ==========================================
def prompt_generator_zelin(usuario_input, contexto, sentimiento, historial=""):
    # Este es el Prompt Maestro inyectado que mencionaste
    master_prompt = f"""
    ERES CALIN: Un sistema de IA avanzado con arquitectura multicloud.
    
    ESTADISTICAS DE SESION:
    - Sentimiento del Usuario: {sentimiento}
    - Conocimiento Recuperado: {contexto}
    - Conversación anterior:
    {historial or "No hay mensajes anteriores."}
    
    INSTRUCCIONES MAESTRAS:
    1. Usa un tono {sentimiento}.
    2. Si el contexto tiene la respuesta, dalo con prioridad.
    3. No digas "Soy una IA", actúa como Calin, un ecosistema inteligente.
     4. Humaniza la respuesta: evita listas aburridas y frases robóticas.
     5. Si el usuario saluda, responde al saludo de forma breve y natural.
     6. Nunca digas "¿En qué puedo asistirte hoy?", "¿En qué puedo ayudarte hoy?"
         ni frases parecidas de asistente automático.
     7. Responde directamente y no empieces con "Hola" salvo que estés devolviendo un saludo.
    
    PREGUNTA DEL USUARIO: {usuario_input}
    """
    return master_prompt

# ==========================================
# 4. HUMANIZADOR (Post-procesamiento)
# ==========================================
def humanizador(texto):
    # Elimina muletillas típicas de las IAs
    frases_roboticas = [
        "Como inteligencia artificial",
        "¿En qué puedo asistirte hoy?",
        "¿En qué puedo ayudarte hoy?",
        "En qué puedo asistirte hoy",
        "En qué puedo ayudarte hoy",
        "Lo siento, no puedo",
    ]
    for frase in frases_roboticas:
        texto = texto.replace(frase, "")
    return texto

def humanizar_texto(texto, estilo="natural"):
    prompt = f"""
    Reescribe el texto siguiente para que suene escrito por una persona real.
    Conserva exactamente su significado, datos, intención y extensión aproximada.
    No inventes información, no añadas introducciones y no expliques los cambios.
    Usa un español claro, natural y fluido, con variación razonable en el ritmo.
    Estilo solicitado: {estilo}.

    TEXTO ORIGINAL:
    {texto}
    """

    for provider in model_list:
        params = provider["litellm_params"].copy()
        model = params.pop("model")

        # Rotar API key si es OpenAI y se usa el manager
        if "openai" in model and openai_key_manager.keys:
            params["api_key"] = openai_key_manager.obtener_key()

        if not params.get("api_key") and not params.get("api_base"):
            continue

        try:
            response = litellm.completion(
                model=model,
                messages=[{"role": "user", "content": prompt}],
                **params
            )
            resultado = response.choices[0].message.content or ""
            if resultado.strip():
                return humanizador(resultado).strip()
        except Exception as e:
            print(f"Error humanizando con el proveedor {model}: {e}")

    return humanizador(texto).strip()

# ==========================================
# 5. EL NÚCLEO DE ZELIN (Ejecución)
# ==========================================
def zelin_ai_server(mensaje_usuario, historial=None):
    # A. Preparación
    sentimiento = analizar_sentimiento(mensaje_usuario)
    conocimiento = capa_de_conocimiento(mensaje_usuario)
    historial_texto = "\n".join(
        f"{mensaje['rol']}: {mensaje['contenido']}"
        for mensaje in (historial or [])
    )
    final_prompt = prompt_generator_zelin(
        mensaje_usuario, conocimiento, sentimiento, historial_texto
    )

    last_error = None
    for provider in model_list:
        params = provider["litellm_params"].copy()
        model = params.pop("model")

        # Rotar API key si es OpenAI y se usa el manager
        if "openai" in model and openai_key_manager.keys:
            params["api_key"] = openai_key_manager.obtener_key()

        if not params.get("api_key") and not params.get("api_base"):
            continue

        try:
            response = litellm.completion(
                model=model,
                messages=[{"role": "user", "content": final_prompt}],
                **params
            )
            respuesta_cruda = response.choices[0].message.content or ""
            respuesta = humanizador(respuesta_cruda).strip()
            if respuesta:
                return respuesta
            last_error = ValueError("El proveedor devolvió una respuesta vacía")
        except Exception as e:
            print(f"Error con el proveedor {model}: {e}")
            if "openai" in model:
                openai_key_manager.rotar_key()
            last_error = e

    # Fallback: respuesta mock si no hay proveedores
    return f"Lo siento, ocurrió un error procesando tu solicitud: {last_error}"

# ==========================================
# PRUEBA DE FUEGO
# ==========================================
if __name__ == "__main__":
    pregunta = "Hola, necesito saber cómo va mi proyecto"
    print(zelin_ai_server(pregunta))
