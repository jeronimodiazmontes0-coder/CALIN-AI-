# Calin AI

Proyecto inicial de servidor IA para el asistente Calin AI.

## Archivos principales

- `main.py`: script principal con la lógica de rotación de modelos y generación de prompt.
- `requirements.txt`: dependencias del proyecto.

## Cómo usar

1. Instala dependencias:

```bash
python -m pip install -r requirements.txt
```

2. Copia la plantilla de ejemplo y actualiza tus claves:

```bash
copy .env.example .env
```

3. Abre `.env` y configura tus valores reales:

- `OPENAI_API_KEY`
- `Groq_API_KEY`
- `TOGETHER_API_KEY`
- `OLLAMA_API_BASE` (opcional, por defecto `http://localhost:11434`)

> Si no usas Ollama local, puedes dejar `OLLAMA_API_BASE` vacío o comentar la línea en `.env`.

4. Ejecuta el servidor de prueba:

```bash
python main.py
```

## Uso en Discord

1. Agrega `DISCORD_TOKEN` a tu `.env`.
2. Asegúrate de que tu bot tenga el permiso de leer mensajes y `Message Content Intent` habilitado.
3. Ejecuta el bot con:

```bash
python bot.py
```

4. En Discord, escríbele al bot con el prefijo `!zelin`:

```text
!zelin ¿Cómo está mi proyecto?
```

## Notas

- El proyecto ahora usa variables de entorno para los proveedores.
- Si no tienes un servidor Ollama local, deja `OLLAMA_API_BASE` sin modificar o apaga ese fallback.

## Chat Android

El cliente Android usa el mismo motor Python. Las claves de los proveedores permanecen en `.env` y nunca se incluyen en la app.

1. En el PC, inicia el servicio: `python api_server.py`.
2. Conecta el teléfono y el PC a la misma Wi-Fi. Obtén la IPv4 del PC con `ipconfig`.
3. Abre `android` en Android Studio. Con JDK 17 y el SDK Android 35 instalados, ejecuta la tarea `assembleDebug`.
4. El APK de depuración se genera en `android/app/build/outputs/apk/debug/app-debug.apk`.
5. En Calin AI, introduce `http://IP-DEL-PC:5000` y pulsa **Guardar**.

El PC debe permanecer encendido y el firewall de Windows debe permitir conexiones privadas al puerto 5000 mientras uses el chat.

<img width="447" height="447" alt="image" src="https://github.com/user-attachments/assets/4fe10748-d8fe-4cdd-8c1e-08ddcdae4e72" />



Nota importante:

Al descargar el código, necesitarás la aplicación VS Code —u otra herramienta de edición de código— para poder ejecutar el bot.

Para iniciarlo, abre el archivo `main.py` y activa el modo de depuración (debug mode). Si aparece un «subway ID» y un mensaje que indica que el bot ha «despertado» (por ejemplo: «Calin AI has awakened»), significa que ya está en funcionamiento.
