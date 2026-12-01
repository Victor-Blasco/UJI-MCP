# 🎓 Pack MCP: Aula Virtual UJI & Google Tasks

Conecta tu asistente de Inteligencia Artificial favorito (**Claude Desktop**, **Antigravity / Agy**, **OpenCode**, **Codex / VS Code**, **Cursor**, **Windsurf**) directamente con el **Aula Virtual de la Universitat Jaume I (Moodle)** y con **Google Tasks**.

---

## ⚡ ¿Qué te permite hacer desde tu IA?

* 📅 **Consultar entregas pendientes:** *"¿Qué prácticas tengo que entregar esta semana en el máster?"*
* 🔄 **Sincronizar con el móvil:** *"Sincroniza todas las entregas del Aula Virtual con mi Google Tasks"* (crea la lista `Aula Virtual UJI` con fechas exactas y links directos).
* 📥 **Descarga inteligente de materiales:** *"Descarga el notebook de Spark de Big Data"* (lo guarda en `01_Teoria/` o `02_Laboratorio/` de forma ordenada).
* 📢 **Revisar avisos de profesores:** *"¿Hay algún aviso nuevo en el foro de Computer Vision o Machine Learning?"*
* 📝 **Estado de entregas y notas:** *"Comprueba si ya he entregado la práctica 1 de SJK004 y si está calificada"*.

---

## 🚀 Instalación Rápida (1 Minuto)

### En Windows
Haz doble clic en **`conectar.bat`** (o ejecuta `python setup.py` en la terminal).

### En Mac / Linux
Abre la terminal en esta carpeta y ejecuta:
```bash
python3 setup.py
```

El asistente interactivo te guiará con este menú:
1. **Opción 1:** Instala las dependencias (`pip install -r requirements.txt`).
2. **Opción 2:** Conecta tu cuenta del Aula Virtual UJI (Login 1 clic en el navegador con la app oficial de Moodle; sin copiar cookies a mano).
3. **Opción 3 (Opcional):** Conecta Google Tasks si quieres sincronización con tu móvil.
4. **Opción 4:** Instala o fusiona automáticamente los MCPs en los clientes de IA que elijas (Claude, Antigravity, OpenCode, VS Code, Cursor).

---

## 🛠️ Configuración en Clientes de IA

Ejecutando `python setup.py --generate all` se crean las plantillas listas en la carpeta `configs/`.

---

### 1. Claude Desktop
Abre tu archivo de configuración de Claude:
* **Windows:** `%APPDATA%\Claude\claude_desktop_config.json`
* **macOS:** `~/Library/Application Support/Claude/claude_desktop_config.json`

Pega o añade el bloque generado en `configs/claude_desktop_config.json`:
```json
{
  "mcpServers": {
    "uji-aulavirtual": {
      "command": "python",
      "args": ["RUTA_ABSOLUTA/aulavirtual_server.py"]
    },
    "google-tasks": {
      "command": "python",
      "args": ["RUTA_ABSOLUTA/gtasks_server.py"]
    }
  }
}
```

---

### 2. Antigravity (Agy)
En tu archivo global `~/.gemini/config/mcp_config.json` (o en `.agents/mcp_config.json`), añade:
```json
{
  "mcpServers": {
    "uji-aulavirtual": {
      "command": "python",
      "args": ["RUTA_ABSOLUTA/aulavirtual_server.py"]
    },
    "google-tasks": {
      "command": "python",
      "args": ["RUTA_ABSOLUTA/gtasks_server.py"]
    }
  }
}
```

---

### 3. OpenCode
En tu archivo de configuración `opencode.json` (o `.opencode/mcp.json`):
```json
{
  "$schema": "https://opencode.ai/config.json",
  "mcp": {
    "servers": {
      "uji-aulavirtual": {
        "command": "python",
        "args": ["RUTA_ABSOLUTA/aulavirtual_server.py"]
      },
      "google-tasks": {
        "command": "python",
        "args": ["RUTA_ABSOLUTA/gtasks_server.py"]
      }
    }
  }
}
```

---

### 4. Codex / VS Code (Roo Code, Cline, GitHub Copilot Agent)
En la carpeta `.vscode/mcp.json` de tu espacio de trabajo:
```json
{
  "servers": {
    "uji-aulavirtual": {
      "command": "python",
      "args": ["RUTA_ABSOLUTA/aulavirtual_server.py"]
    },
    "google-tasks": {
      "command": "python",
      "args": ["RUTA_ABSOLUTA/gtasks_server.py"]
    }
  }
}
```

---

### 5. Cursor / Windsurf
El instalador (Opción 4) lo configura automáticamente en `~/.cursor/mcp.json`.
Si prefieres hacerlo manualmente en la UI, ve a **Settings > Features > MCP**, pulsa **Add new MCP server**:
* **Name:** `uji-aulavirtual`
* **Type:** `command`
* **Command:** `python RUTA_ABSOLUTA/aulavirtual_server.py`

---

## 💻 Uso directo por Terminal (Sin IA)

Si algún día no tienes la IA abierta y solo quieres una consulta rápida por terminal:

```bash
# Ver próximas entregas de todas las asignaturas
python aulavirtual_server.py deadlines

# Ver asignaturas matriculadas
python aulavirtual_server.py courses

# Ver notas del libro de calificaciones (global o por asignatura)
python aulavirtual_server.py grades --course SJK004

# Detectar materiales nuevos o modificados en Moodle
python aulavirtual_server.py new-materials --course SJK004

# Ver avisos y notificaciones de la campana
python aulavirtual_server.py notifications

# Sincronizar entregas pendientes con Google Tasks
python aulavirtual_server.py sync

# Crear una tarea rápida en Google Tasks
python gtasks_server.py add "Estudiar examen parcial" --due 2026-11-20
```

---

## 🔒 Privacidad y Seguridad
* **100% Local:** Ningún token ni contraseña sale de tu ordenador ni pasa por ningún servidor intermedio.
* **Token persistente:** Utiliza la API oficial de Web Services de Moodle Mobile de la UJI, evitando tener que repetir el login de 2FA continuamente.
* **Descargas restringidas:** Solo se descargan archivos por HTTPS desde el Aula Virtual y desde exportaciones de Google Docs, Slides, Drive y Colab. Cualquier otra URL se bloquea.
* **Modo solo lectura:** Define `UJI_MCP_READONLY=1` en la configuración del cliente MCP (`"env": {"UJI_MCP_READONLY": "1"}`) y el modelo solo tendrá herramientas de consulta. Se desactivan las descargas, la sincronización con Google Tasks y cualquier escritura en Google Tasks (crear, editar, completar y borrar). La CLI no se ve afectada si no defines la variable.

---

## 🛡️ Modelo de Amenazas (Threat Model)

Al exponer herramientas de Moodle y Google Tasks a un LLM, existen riesgos específicos que se mitigan por diseño:

| Amenaza | Vector de ataque | Mitigación implementada |
|---|---|---|
| **Prompt Injection indirecto** | Un aviso en un foro o el enunciado de una tarea contiene instrucciones maliciosas dirigidas al LLM para borrar tareas o descargar archivos. | Modo `UJI_MCP_READONLY=1` que elimina del servidor MCP todas las herramientas de escritura (`download_course_file`, `sync_assignments_to_gtasks`, `create/update/complete/delete_task`). |
| **SSRF / Descarga arbitraria** | El modelo invoca `download_course_file` con una URL externa o HTTP sin cifrar para exfiltrar el token o bajar archivos no confiables. | `_validate_download_url` exige HTTPS y restringe el host a `ALLOWED_DOWNLOAD_HOSTS` (Moodle UJI y exportaciones de Google). El `wstoken` solo se adjunta si el host coincide exactamente con `MOODLE_HOST`. |
| **Path Traversal** | Nombres de archivo manipulados (`../../...`) para sobrescribir ficheros fuera de la carpeta de la asignatura. | `_sanitize_filename` limpia separadores y caracteres inválidos, y `target_path.is_relative_to(target_dir)` verifica la ruta resuelta antes de escribir en disco. |
| **Exposición de credenciales locales** | Lectura de tokens por otros usuarios del sistema o fuga en memoria durante la validación. | `aulavirtual_token.json` se guarda con permisos `0600` (propietario) y `_verify_and_save_token` valida candidatos pasándolos por parámetro sin escribirlos en `os.environ`. |

> **Limitaciones conocidas:** la API de Moodle Mobile exige enviar `wstoken` como parámetro de consulta al descargar ficheros (`pluginfile.php`), y el asistente de login levanta un puente HTTP temporal en `127.0.0.1` únicamente mientras dura el inicio de sesión interactivo.

---

## 🧪 Tests

La suite de tests unitarios (seguridad, validación de URLs, sanitización de rutas, autenticación, caché de cursos y modo solo lectura) utiliza `pytest`:

```bash
pip install pytest
pytest -v
```


---

## 🔍 Modo Debug y Diagnóstico

Si en algún momento necesitas ver las trazas de comunicación con el Aula Virtual o depurar una sincronización:
```bash
python setup.py --debug
# o directamente en el servidor:
python aulavirtual_server.py --debug --login
```
Esto habilitará el visor de logs en el menú y registrará las llamadas en `aulavirtual.log`.
