# PhD Compass

[English](README.md)

**Buscas un supervisor para tu doctorado. ¿Cómo sabes a quién vale la pena escribirle?**

Un ranking no te lo puede decir. No sabe qué pregunta te da curiosidad, qué sabes hacer ya ni qué quieres aprender.

PhD Compass empieza por ahí. Es un programa pequeño que funciona en tu computadora y se abre en el navegador. Primero te entrevista. Después añades los nombres que vas encontrando, y tu agente de IA lee su trabajo y vuelve con evidencia: las frases exactas y dónde las encontró. A quién escribir lo decides tú.

```mermaid
flowchart LR
  A[Respondes<br>una entrevista] --> B[Añades un nombre<br>que te interesa]
  B --> C[Tu agente lee<br>su trabajo]
  C --> D[Cinco respuestas separadas,<br>con evidencia]
  D --> E[Tú decides<br>a quién escribir]
```

Sirve para cualquier área de investigación.

## Cinco preguntas en lugar de una nota

| Pregunta | Ten en cuenta |
|---|---|
| ¿Su ciencia se acerca a lo que quieres hacer? | No basta con que el tema suene parecido. Deberías poder decir qué aportarías y qué aprenderías |
| ¿Supervisa estudiantes de doctorado? | Hay investigadores excelentes que no lo hacen |
| ¿Hay una plaza o financiación? | Si no encuentras una vacante, la ciencia es igual de interesante |
| ¿Está en un lugar al que puedes ir? | Solo cuentan los límites que tú escribiste |
| ¿Hay suficiente para escribir un buen primer mensaje? | Depende de la ciencia, la supervisión y el lugar. No depende de la vacante |

El programa no las suma en un número. Una persona puede ser perfecta para tu investigación e imposible para tu vida, y conviene que veas las dos cosas.

## Empezar

Necesitas Python 3.11 o posterior.

```powershell
# Windows
git clone https://github.com/johnnyzxc5/phd-compass.git
cd phd-compass
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe hub.py serve
```

```bash
# macOS / Linux
git clone https://github.com/johnnyzxc5/phd-compass.git
cd phd-compass
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python hub.py serve
```

Se abre el navegador con la entrevista. Pulsa **English / Español** para cambiar el idioma.

1. **Responde la entrevista.** Solo tres respuestas son obligatorias. La más importante es la primera: *robótica* es un tema en el que trabajan miles de profesores; *¿cómo puede un robot notar que está a punto de fallar?* es una pregunta, y ya descarta a la mayoría.
2. **Añade una pista:** un profesor, un grupo o un proyecto que te llamó la atención. Al principio todo aparece como *sin evaluar*, y es lo correcto, porque nadie ha comprobado nada.
3. **Pídele a tu agente que la investigue** y lee sus respuestas con la evidencia al lado.

La [primera sesión explicada paso a paso](docs/first-session.md) está en inglés.

## Deja que tu agente lea

La entrevista y la lista funcionan sin IA. Para investigar a una persona necesitas un agente que pueda abrir páginas web y archivos, por ejemplo Codex. Puedes pedirle que lo instale todo:

> Instala PhD Compass desde este repositorio en una carpeta separada. Lee AGENTS.md y docs/installation.md. Crea un entorno virtual e instala los requisitos y las dos skills sin reemplazar skills existentes. Usa phd-compass-setup para entrevistarme en español. Muéstrame el perfil y sus restricciones para que los confirme antes de investigar. Guarda mi perfil, evidencia y credenciales fuera de Git. Abre el explorador local cuando esté listo.

O instalar tú las dos skills:

```bash
python scripts/install.py --host codex
```

Después usa **`$phd-compass-setup`** para la entrevista y **`$phd-supervisor-research`** para investigar un nombre. Para Claude Code existe `--host claude`, y para cualquier otro agente `--skill-dir`.

Por ahora, solo **Codex y Antigravity** pueden producir respuestas revisadas, porque el programa las comprueba con el registro de la conversación. Con otros agentes, también con Claude Code, puedes hacer la entrevista, mantener tu lista y guardar notas, que quedan marcadas como no verificadas.

## Lo que no hace

* No envía correos ni solicitudes. A las personas les escribes tú.
* No predice si alguien te va a responder, a aceptar o si tiene financiación.
* Muestra de dónde sale cada afirmación. Eso no la hace cierta, así que lee los artículos antes de escribir.
* Si una página no se puede abrir, la respuesta queda como desconocida. Nunca cuenta en contra de la persona.
* El programa es gratuito y no necesita claves. Tu agente puede necesitar su propia cuenta y tener sus límites. Buscar en OpenAlex es opcional y puede necesitar una clave tuya.

## Tus datos

Tu perfil, tu lista y tus notas se quedan en una carpeta de tu computadora, `~/.phd-compass/`, fuera de este repositorio. Para usar otra carpeta, define `PHD_COMPASS_HOME` antes de abrir el programa. El programa solo acepta conexiones desde tu propia computadora. Cuando tu agente busca artículos, la búsqueda sí llega a servicios como OpenAlex o arXiv.

## Más información

El [README principal](README.md) enlaza la documentación completa, que está en inglés. Esta es la primera versión pública, v0.1.0. Viene de una herramienta privada de su autor y no incluye su perfil ni su lista de profesores.

Licencia: [MIT](LICENSE).
