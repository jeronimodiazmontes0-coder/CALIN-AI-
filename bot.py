import os
import asyncio
import json
import re
import sys

import discord
from dotenv import load_dotenv

from main import humanizar_texto, zelin_ai_server

load_dotenv()

discord_token = os.getenv("DISCORD_TOKEN")
if not discord_token:
    raise RuntimeError("DISCORD_TOKEN no está configurado en el archivo .env")

intents = discord.Intents.default()
intents.message_content = True

client = discord.Client(intents=intents)
base_path = os.path.dirname(sys.executable if getattr(sys, "frozen", False) else __file__)
historial_path = os.path.join(base_path, "chats.json")
historiales = {}
nombres_usuarios = {}
nombres_pendientes = set()


def cargar_historiales():
    global historiales
    try:
        with open(historial_path, "r", encoding="utf-8") as archivo:
            historiales = json.load(archivo)
    except (FileNotFoundError, json.JSONDecodeError):
        historiales = {}


def guardar_historiales():
    with open(historial_path, "w", encoding="utf-8") as archivo:
        json.dump(historiales, archivo, ensure_ascii=False, indent=2)


cargar_historiales()


@client.event
async def on_ready():
    print(f"Zelin ha despertado como {client.user}")


@client.event
async def on_message(message):
    if message.author.bot:
        return

    contenido = message.content.strip()

    if contenido.lower().startswith("!humanizar"):
        argumentos = contenido[len("!humanizar"):].strip()
        estilos = {"natural", "profesional", "casual"}
        partes = argumentos.split(maxsplit=1)
        tiene_estilo = partes and partes[0].lower() in estilos
        estilo = partes[0].lower() if tiene_estilo else "natural"
        texto = partes[1] if tiene_estilo and len(partes) > 1 else argumentos if not tiene_estilo else ""

        if not texto:
            await message.channel.send(
                "Usa: `!humanizar [natural|profesional|casual] tu texto aquí`"
            )
            return

        respuesta = await asyncio.to_thread(humanizar_texto, texto, estilo)
        for inicio in range(0, len(respuesta), 1900):
            await message.channel.send(respuesta[inicio:inicio + 1900])
        return

    if contenido.lower().startswith("!zelin"):
        pregunta = contenido[6:].strip()
    else:
        pregunta = contenido

    if not pregunta:
        pregunta = "Responde directamente y pregunta cómo puedes ayudarle, sin empezar con Hola."

    clave_conversacion = f"{message.guild.id if message.guild else 'directo'}:{message.channel.id}:{message.author.id}"

    if clave_conversacion in nombres_pendientes:
        nombre = re.sub(r"^(me llamo|soy)\s+", "", pregunta, flags=re.IGNORECASE).strip()
        nombre = nombre[:40]
        if nombre:
            nombres_usuarios[clave_conversacion] = nombre
            nombres_pendientes.discard(clave_conversacion)
            await message.channel.send(f"Mucho gusto, {nombre}. Te recordaré para la próxima.")
        else:
            await message.channel.send("No alcancé a entender tu nombre. Escríbelo otra vez, por favor.")
        return

    if pregunta.lower().strip() in {"hola", "holaa", "holaaa", "buenas", "buenos días", "buenas tardes"}:
        nombres_pendientes.add(clave_conversacion)
        await message.channel.send("¡Hola! Qué gusto leerte. ¿Cómo te llamas?")
        return

    historial = historiales.get(clave_conversacion, [])[-10:]
    respuesta = await asyncio.to_thread(zelin_ai_server, pregunta, historial)
    if not respuesta or not respuesta.strip():
        respuesta = "Zelin no pudo generar una respuesta esta vez. Inténtalo de nuevo."

    historial.extend([
        {"rol": "Usuario", "contenido": pregunta},
        {"rol": "Zelin", "contenido": respuesta},
    ])
    historiales[clave_conversacion] = historial[-10:]
    guardar_historiales()
    await message.channel.send(respuesta)


try:
    client.run(discord_token)
except discord.errors.LoginFailure as e:
    print(f"Error de login: {e}. Verifica que el DISCORD_TOKEN sea válido.")
except Exception as e:
    print(f"Error al ejecutar el bot: {e}")

