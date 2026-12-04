import os
from dotenv import load_dotenv

load_dotenv()

# ==========================================
# GESTOR DE API KEYS DE OPENAI (Y OTROS PROVEEDORES)
# ==========================================

class OpenAIKeyManager:
    """Gestiona y rota múltiples API Keys de OpenAI o de otros proveedores de manera segura."""
    
    def __init__(self, env_prefix="OPENAI_API_KEY"):
        self.env_prefix = env_prefix
        self.keys = self._cargar_keys()
        self.current_index = 0

    def _cargar_keys(self):
        keys = []
        # Cargar clave principal ej: OPENAI_API_KEY o GROQ_API_KEY
        primary = os.getenv(self.env_prefix)
        if primary:
            keys.append(primary)
            
        # Cargar claves numeradas ej: OPENAI_API_KEY_1, OPENAI_API_KEY_2...
        for i in range(1, 20):
            key = os.getenv(f"{self.env_prefix}_{i}")
            if key:
                keys.append(key)
                
        return keys

    def obtener_key(self):
        """Retorna la siguiente API Key disponible en rotación."""
        if not self.keys:
            return None
        key = self.keys[self.current_index]
        return key

    def rotar_key(self):
        """Pasa a la siguiente API Key en caso de error o límite excedido."""
        if len(self.keys) > 1:
            self.current_index = (self.current_index + 1) % len(self.keys)
            return self.obtener_key()
        return None

    def agregar_key(self, nueva_key):
        """Permite añadir una nueva key en tiempo de ejecución."""
        if nueva_key and nueva_key not in self.keys:
            self.keys.append(nueva_key)

# Instancia por defecto para OpenAI
openai_key_manager = OpenAIKeyManager("OPENAI_API_KEY")

def get_openai_api_key():
    """Función de utilidad para obtener la clave actual."""
    return openai_key_manager.obtener_key()
