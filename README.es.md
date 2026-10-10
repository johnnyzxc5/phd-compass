# PhD Compass

Un espacio local y de código abierto para encontrar supervisores de doctorado con quienes valga la pena tener una conversación científica.

Combina una entrevista de calibración, una skill de investigación con evidencia, herramientas ejecutables y un explorador en el navegador. Se adapta a tu área, preparación, intereses, lo que quieres aprender y tus restricciones. No incluye el perfil ni los datos del autor original.

## Instalar

Necesitas Python 3.11 o posterior. Descarga o clona el repositorio y abre una terminal en su carpeta.

```powershell
# Windows
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe hub.py serve
```

```bash
# macOS / Linux
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python hub.py serve
```

Abre el enlace local que aparece. Pulsa **English / Español**, responde la entrevista y confirma el resumen. Añade después una pista: un profesor, grupo o proyecto pendiente de investigar.

Los datos personales quedan en `~/.phd-compass/`. Puedes cambiar esa ubicación con la variable de entorno `PHD_COMPASS_HOME`. La aplicación no requiere una API key de un modelo: usa el agente de IA que tú tengas, con sus propias condiciones de acceso. OpenAlex es opcional y puede requerir una clave o cuota propia.

## Pedírselo a un agente

> Instala PhD Compass desde este repositorio en una carpeta separada. Lee AGENTS.md y docs/installation.md. Crea un entorno virtual e instala los requisitos y las dos skills sin reemplazar skills existentes. Usa phd-compass-setup para entrevistarme en español. Muéstrame el perfil y sus restricciones para que los confirme antes de investigar. Guarda mi perfil, evidencia y credenciales fuera de Git. Abre el explorador local cuando esté listo.

Instalación de skills para Codex:

```bash
python scripts/install.py --host codex
```

Invoca `$phd-compass-setup` y después `$phd-supervisor-research`. La instalación también admite Claude y una carpeta explícita. La revisión con vinculación al transcript está implementada para **Codex y Antigravity**. Otros agentes pueden calibrar, mantener pistas y producir notas sin verificar; no deben saltarse esta validación para fabricar investigación revisada.

La ciencia, supervisión, preparación para contacto, financiación, geografía y preferencias personales se evalúan por separado. Una vacante no es requisito para que la ciencia sea interesante. El sistema no manda correos ni solicitudes automáticamente y no predice aceptación.

Documentación técnica y comandos: [README principal](README.md). Licencia: [MIT](LICENSE).
