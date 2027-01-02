<div align="center">

<img src="docs/assets/banner.svg" alt="NIGHTCRAWLER — v5.0.0 Compás" width="100%">

### La sala de control para streaming en directo
#### Vigilancia · Grabación · Restream multidestino · Moderación con IA

🌐 **Español** · [Deutsch](README.md) · [English](README.en.md)

[![Licencia: GPL v3](https://img.shields.io/badge/Licencia-GPLv3-blue.svg?style=for-the-badge&logo=gnu)](LICENSE)
[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-3776AB.svg?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![CI](https://img.shields.io/github/actions/workflow/status/itsamemedev/Telegram-Stream-Info-Bot/ci.yml?branch=main&style=for-the-badge&label=CI&logo=githubactions&logoColor=white)](../../actions/workflows/ci.yml)
[![CodeQL](https://img.shields.io/github/actions/workflow/status/itsamemedev/Telegram-Stream-Info-Bot/codeql.yml?branch=main&style=for-the-badge&label=CodeQL&logo=github&logoColor=white)](../../actions/workflows/codeql.yml)
[![Release](https://img.shields.io/github/v/release/itsamemedev/Telegram-Stream-Info-Bot?style=for-the-badge&label=Release&logo=github&color=E8C86A&labelColor=0C0B09)](https://github.com/itsamemedev/Telegram-Stream-Info-Bot/releases/latest)

[![Telegram](https://img.shields.io/badge/Telegram-Bot-26A5E4?style=flat-square&logo=telegram&logoColor=white)](#️-manejo)
[![Discord](https://img.shields.io/badge/Discord-67%20comandos-5865F2?style=flat-square&logo=discord&logoColor=white)](#️-manejo)
[![Kick · Twitch · YouTube](https://img.shields.io/badge/Restream-Kick%20%C2%B7%20Twitch%20%C2%B7%20YouTube-53FC18?style=flat-square)](#-restream)
[![SQLite · MariaDB](https://img.shields.io/badge/Base%20de%20datos-SQLite%20%C2%B7%20MariaDB-003545?style=flat-square&logo=mariadb&logoColor=white)](#️-base-de-datos)
[![Prometheus · Grafana](https://img.shields.io/badge/Monitorizaci%C3%B3n-Prometheus%20%C2%B7%20Grafana-E6522C?style=flat-square&logo=prometheus&logoColor=white)](#-monitorización)

[![Web: lafap.de](https://img.shields.io/badge/Web-lafap.de-E8C86A?style=for-the-badge&logo=firefoxbrowser&logoColor=0C0B09&labelColor=0C0B09)](https://lafap.de)
[![Discord](https://img.shields.io/badge/Discord-Unirse%20a%20la%20comunidad-5865F2?style=for-the-badge&logo=discord&logoColor=white&labelColor=0C0B09)](https://discord.gg/psvnxm7tSV)

<br>

> **Un stream de TikTok sale en directo → se detecta, se graba, se retransmite a
> Kick, Twitch y YouTube, se modera y se comenta en los tres chats — de forma
> totalmente automática, en un solo servidor, sin suscripción en la nube.**

</div>

### De un vistazo

| | |
|---|---|
| **Para qué** | Vigilancia en directo, grabación y restream multidestino de streams de TikTok, con moderación por IA en Kick, Twitch y YouTube |
| **Para quién** | Operadores que lo quieren en hardware **propio** — un servidor Linux, sin SaaS, sin plataforma ajena entre el stream y los destinos |
| **Funciona en** | Ubuntu/Debian con systemd, Python 3.12–3.14, ffmpeg, streamlink, yt-dlp — base de datos SQLite o MariaDB |
| **Manejo** | Telegram, Discord (67 comandos) y un panel web con seis temas en alemán, inglés y español — los ajustes, directamente en el panel |
| **Monitorización** | 19 agentes vigilantes, mapa de situación en tiempo real, Prometheus y Grafana con reglas de alerta |
| **Calidad** | más de mil contratos, CI en tres versiones de Python y contra el estado de producción congelado, `pip-audit`, CodeQL |
| **Licencia** | GPL-3.0-or-later |

---

## 📋 Contenido

- [✨ Qué hace NIGHTCRAWLER](#-qué-hace-nightcrawler) · [📦 Instalación](#-instalación) · [🔄 Actualizar y ampliar](#-actualizar-y-ampliar)
- [⚙️ Ajustes](#️-ajustes) · [🗄️ Base de datos](#️-base-de-datos) · [🕹️ Manejo](#️-manejo)
- [📡 Restream](#-restream) · [🧠 AZRAEL y los vigilantes](#-azrael-y-los-vigilantes) · [🖥️ Panel](#️-panel)
- [📈 Monitorización](#-monitorización) · [🚀 Operación](#-operación) · [🛡️ Seguridad](#️-seguridad)
- [🩺 Diagnóstico](#-diagnóstico) · [🆕 Novedades en v5.1](#-novedades-en-v51) · [Novedades en v5.0](#-novedades-en-v50) · [Novedades en v4.6](#-novedades-en-v46) · [📊 Estado del proyecto](#-estado-del-proyecto) · [💸 Apoyar](#-apoyar) · [📄 Licencia](#-licencia)

---

## ✨ Qué hace NIGHTCRAWLER

| | | |
|---|---|---|
| **🔍 Detectar** — sondeo adaptativo con histéresis anti-parpadeo; cada fila del panel dice cuándo se comprobó por última vez | **⏺️ Grabar** — grabador en tres etapas (ffmpeg → streamlink → yt-dlp) con comprobación previa, control de la pista de audio y detección de bloqueos | **📡 Retransmitir** — Kick, Twitch y YouTube a la vez, verificación de destinos contra las API de las plataformas |
| **🛡️ Moderar** — SENTINEL-SHIELD contra doxxing y odio, determinista y **antes** de cualquier IA | **🤖 Participar** — AZRAEL responde en tres chats, reacciona a la emisión y aparece en la imagen | **📊 Evaluar** — panel con 397 rutas de API, grafo de conocimiento, diario de ingresos con cadena de hashes, PWA |

```mermaid
flowchart TB
    TG["📨 Telegram"]:::ein --> BOT
    DC["🎮 Discord<br/>67 comandos"]:::ein --> BOT
    TT["🎥 TikTok<br/>detección en directo + chat"]:::ein --> BOT
    BOT["bot.py<br/>monolito · 30.765 líneas"]:::core
    BOT -->|configure| NC["nc/ — 275 módulos<br/>43 blueprints"]:::lib
    BOT --> BRAIN["brain/ — 19 agentes vigilantes"]:::brain
    BOT --> DB[("SQLite o MariaDB<br/>+ ajustes")]:::db
    BOT --> PROM["/metrics → Prometheus → Grafana"]:::lib
    BOT --> OUT["🟢 Kick · 🟣 Twitch · 🔴 YouTube"]:::out
    classDef ein fill:#1c2b3a,stroke:#2de1c2,color:#e6edf3
    classDef core fill:#3a2415,stroke:#ff8c42,stroke-width:2px,color:#ffd9a0
    classDef lib fill:#1a2430,stroke:#7fe7d4,color:#e6edf3
    classDef brain fill:#241c3a,stroke:#a78bfa,color:#e6edf3
    classDef db fill:#14202c,stroke:#8fd3f4,color:#e6edf3
    classDef out fill:#1c2b1e,stroke:#53fc18,color:#e6edf3
```

---

## 📦 Instalación

```bash
git clone https://github.com/itsamemedev/Telegram-Stream-Info-Bot.git ~/nightcrawler
bash ~/nightcrawler/tools/installer.sh        # --express = menos preguntas, --unattended = ninguna
```

En Windows: `tools\install.bat`. El script explica cada paso, pregunta antes de
cada cambio, crea el venv y el `.env`, instala los paquetes del sistema, lo
comprueba con `bot.py --selfcheck` y, si se desea, configura el arranque
automático. Una segunda ejecución actualiza una instalación existente en lugar
de sobrescribirla.

**A mano:**

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
sudo apt install -y ffmpeg streamlink yt-dlp
cp .env.example .env && nano .env      # como mínimo BOT_TOKEN
python3 bot.py
```

Requisitos: Linux con systemd, **Python 3.12 como mínimo** (con 3.11 `bot.py`
no se puede analizar), 4 núcleos y 4 GB de RAM (recomendado 8 núcleos, 16 GB).

---

## 🔄 Actualizar y ampliar

**El código nuevo** se instala con la función de actualización — en el panel
(Resumen → estado del software) o con `/update` en Telegram. Trae el estado de
este repositorio, lo arranca a modo de prueba en una carpeta aparte y solo entonces
lo instala; después hay que reiniciar el servicio (botón en el panel).

**Volver atrás**: en el panel, con `/update zurueck` o, si el bot ya no arranca, en
el servidor:

```bash
python3 tools/zurueck.py             # muestra a dónde se vuelve y pregunta
sudo systemctl restart tiktok-bot
```

**Lo que falta** lo instala `tools/update.sh`:

```bash
bash tools/update.sh                 # guiado: comprueba, muestra el plan y pregunta por complementos
bash tools/update.sh --check         # solo comprobar, código de salida 1 si falta algo
bash tools/update.sh --mariadb       # mudar la base de datos de SQLite a MariaDB
```

En modo guiado pregunta por todo lo que falta: **Prometheus** (con **Grafana**),
paquetes opcionales de Python y — si la base de datos sigue en SQLite — la
mudanza a **MariaDB**. En modo desatendido y con `--check` no pregunta ni
dispara nada.

---

## ⚙️ Ajustes

**En el panel, pestaña “Ajustes”.** Las unas 600 variables de `.env.example`
con grupo, valor por defecto y descripción, con búsqueda. Cada fila indica de
dónde viene el valor — *fijado en el panel*, *desde .env* o *por defecto*. Se
guarda en la base de datos y, en el siguiente arranque, tiene prioridad sobre
`.env`:

```
panel (base de datos)   ›   .env   ›   valor por defecto del código
```

- **“Importar desde .env”** copia `.env` una vez a la base de datos.
- **“Volver a .env”** borra una entrada; vuelve a valer el archivo.
- Muchos valores solo se leen al arrancar — reinicia el servicio tras guardar.
- **Los secretos** (tokens, claves, contraseñas) solo se pueden escribir; el
  panel muestra *si* están fijados, nunca el valor.

> [!IMPORTANT]
> **Solo en `.env`** — desde el panel serían un botón de control remoto del
> servidor: la conexión a la base de datos (`DB_*`, `MARIADB_*`), el acceso al
> panel (`DASHBOARD_TOKEN`, `DASHBOARD_PIN`, `WEB_HOST`, puerto, TLS,
> `TRUSTED_PROXIES`) y todo lo que decide código, programas o rutas
> (`UPDATE_*`, `*_CMD`, `*_BIN`, `*_DIR`, `*_PATH`).

> [!WARNING]
> **`.env` nunca va al repositorio.** Contiene cookies, tokens OAuth y claves de
> stream.

---

## 🗄️ Base de datos

Desde v5.3.1 MariaDB es el valor por defecto para instalaciones **nuevas**: el
instalador configura servidor, base de datos, usuario, el controlador C y los
ajustes; si el servidor no se puede configurar, se queda en SQLite y lo dice.
SQLite (un archivo, sin servicio) sigue siendo el valor por defecto donde ya hay
datos en SQLite, sin gestor de paquetes o con menos de 1 GB de RAM. Para una
instalación SQLite existente, `bash tools/update.sh --mariadb` instala el
servidor, crea la base de datos y el usuario, detiene el bot un momento, muda
**cada tabla**, **vuelve a contar** y solo entonces fija `DB_BACKEND=mariadb`
en `.env` (antes guarda `.env.vor-mariadb-<hora>`). Un destino con datos no se
sobrescribe nunca.

> [!TIP]
> **Vuelta atrás:** el archivo SQLite queda intacto. `DB_BACKEND=sqlite` en
> `.env` y reiniciar.

El **vigilante de la base de datos** mide cada cinco minutos el tiempo de
respuesta, el tamaño, el crecimiento, el diario de SQLite (`-wal`) y si el
esquema coincide con el código.

---

## 🕹️ Manejo

### Telegram

| Comando | Efecto |
|---|---|
| `/tiktok` `‹nombre›` | Análisis del perfil de una cuenta de TikTok |
| `/live` `@usuario` | Comprobar ahora si está en directo |
| `/quelle` `‹nombre›` | Medir las fuentes del stream de un usuario en directo, con la solución |
| `/track` `‹nombre›` · `/untrack` · `/track_exact` · `/bulkadd` | Seguir usuarios de TikTok |
| `/pause` · `/resume` · `/unpause` | Pausar y reanudar el seguimiento |
| `/tracklist` · `/recstatus` · `/stoprec` | Cuentas seguidas, grabaciones en curso, detener una grabación |
| `/cleanup` · `/quota` · `/teststream` | Limpiar grabaciones antiguas, cuota de almacenamiento, autoprueba del grabador |
| `/suche` `‹palabras› [@nombre]` | Buscar en todas las grabaciones: voz, chat, notas; un botón envía el punto como clip |
| `/stats` · `/topusers` · `/summary` · `/einnahmen` | Estadísticas, top de streamers, resumen diario, ingresos y donaciones |
| `/ai` · `/aireset` · `/brain` · `/report` | Preguntar a AZRAEL, reiniciar el contexto de IA, estado del cerebro, informe semanal |
| `/cookies` · `/sysres` · `/logs` · `/diag` | Cookies, recursos del sistema, últimos errores, diagnóstico completo |
| `/about` · `/help` · `/start` · `/update` | Acerca de, ayuda, inicio, instalar actualización (solo Telegram) |
| `/spenden` | Apoyar el proyecto: PayPal y direcciones cripto |
| `/userinfo` `[@nombre \| ID]` | Perfil de Telegram de una persona: nombre, ID, bio, foto (solo Telegram) |

**Discord — 67 comandos:** los comunes llevan el mismo nombre que en Telegram;
además análisis (`/status`, `/streaminfo`), seguimiento (`/livenow`,
`/restream_status`, `/follow`), clips (`/clips`, `/clip`, `/clipoftheweek`),
comunidad (`/rank`, `/leaderboard`, `/daily`, `/profile`, `/event`), moderación
(`/warn`, `/purge`, `/kick`, `/ban`, `/timeout`) y administración del servidor
(`/setup_community`, `/setup_targets`, `/create_channel`, …). Lista completa en
el [README en inglés](README.en.md#️-operating-it).

---

## 📡 Restream

Kick, Twitch y YouTube a la vez mediante `tee` de ffmpeg. En cuanto hay un
destino adicional se transcodifica (fotogramas clave cada 2 s), porque las tres
plataformas exigen GOP distintos. Un destino solo cuenta como en línea cuando la
propia plataforma lo confirma: 90 s de gracia, tres fallos seguidos, “desconocido”
no es “sin conexión”. Activar: `KICK_STREAM_KEY`, `TWITCH_ENABLED` +
`TWITCH_STREAM_KEY`, `YOUTUBE_ENABLED` + `YOUTUBE_STREAM_KEY` — en el panel o en
`.env`.

---

## 🧠 AZRAEL y los vigilantes

`brain/` es un núcleo de IA independiente con base de datos propia; sin él, el
bot arranca igual. AZRAEL responde con Anthropic (con clave), en local con
ik_llama.cpp (Qwen3-14B-Uncensored, `sudo bash tools/ikllama.sh`) o mediante API gratuitas, con control de presupuesto.

| Agente | Vigila | Agente | Vigila |
|---|---|---|---|
| `health` | estado general | `restream_sentinel` | destinos de restream que fallan en silencio |
| `recovery` | grabaciones atascadas | `toxicity` | oleadas de toxicidad en el chat |
| `scout` | nuevas fuentes en directo | `uptime` | conexiones de chat |
| `analytics` | cifras y tendencias | `recording` | grabaciones cuyo archivo no crece |
| `learning` | grafo de conocimiento | `proxy` | éxito de las peticiones a TikTok, bloqueos 403 |
| `sentinel` | CrowdSec | `swap` | uso del swap |
| `disk` | espacio en disco | `datenbank` | tiempo de respuesta, crecimiento, diario, esquema |
| `prometheus` | la central de alertas: accesible, lee el bot, reglas, alertas activas — la reinicia | `grafana` | acceso, fuente de datos, panel — lo reinicia |
| `last` | quién ocupa los núcleos (Whisper, modelo de lenguaje, codificaciones, Chromium …), con remedio | `antwort` | se dirigieron a AZRAEL y no respondió — por plataforma, con el motivo |
| `plattform` | título y espectadores en Kick, Twitch, YouTube — fallos seguidos, con remedio | | |

**SENTINEL-SHIELD** detecta doxxing, odio y amenazas de forma determinista,
antes de cualquier IA, con normalización de leetspeak, homoglifos y caracteres
invisibles — afinado para **cero falsos positivos**.

---

## 🖥️ Panel

En `127.0.0.1:8050` — desde fuera **solo** con un túnel SSH:
`ssh -L 3000:localhost:8050 ubuntu@<ip-del-servidor>` y luego
`http://localhost:3000`.

Pestañas: **Resumen** (cifras, estado del software, **mapa de situación** con
núcleo, siete estaciones, los vigilantes en su puesto y los usuarios en
directo) · Control · Streams · Comunidad · **Sistema** (recursos, túnel,
Prometheus y Grafana, registro en vivo) · AZRAEL Brain · Operación · Insights ·
**Ajustes**. Temas: Latón (oscuro) · Plano (claro) · Contraste (WCAG AAA) ·
Fósforo (noche) · Leitstand (azul neón) · Signal (naranja sobre
negro). Instalable como **PWA** en el móvil.

---

## 📈 Monitorización

```bash
sudo bash tools/observability.sh --grafana     # o guiado: bash tools/update.sh
```

Prometheus como servicio propio solo en `127.0.0.1` lee `/metrics`; Grafana
trae un panel en el que **cada** métrica tiene su gráfico. Sin admin/admin: la
contraseña se genera y queda en `.env` como `GRAFANA_ADMIN_PASSWORD`. **16
reglas de alerta** probadas con `promtool`. El panel (Sistema → “Prometheus &
Grafana”) comprueba si Prometheus lee de verdad el bot.

---

## 🚀 Operación

```bash
sudo systemctl enable --now nightcrawler
journalctl -u nightcrawler -f
curl -s localhost:8050/healthz | python3 -m json.tool
```

La vía normal es la función de actualización (panel o `/update`) seguida de un
reinicio. Alternativa: `tools/deploy.sh <build.zip>` comprueba en un directorio
aparte y restaura la copia si algo falla. Detalles en
**[`docs/en/DEPLOY.md`](docs/en/DEPLOY.md)**.

---

## 🛡️ Seguridad

- El panel escucha solo en `127.0.0.1` (impuesto si no hay token ni PIN).
- `.env` nunca está en el repositorio ni en el archivo de entrega.
- Acceso, comandos, rutas y conexión a la base de datos solo desde `.env`.
- Cookies, claves y tokens se ocultan antes de escribir el registro.
- **No mezclar dinero:** la telemetría de donaciones son **estimaciones**; el
  diario de ingresos son **pagos** contabilizados. Los regalos de TikTok van al
  streamer seguido y no entran en ninguna suma.

¿Una vulnerabilidad? → **[`docs/en/SECURITY.md`](docs/en/SECURITY.md)**, por favor sin issue público.

---

## 🩺 Diagnóstico

```bash
curl -s localhost:8050/api/selftest | python3 -m json.tool
```

Cada hallazgo con el comando que lo soluciona. ¿En directo pero sin restream?
En Telegram, `/quelle ‹nombre›` mide cada vía hacia la dirección del stream.
Más en **[`docs/en/TROUBLESHOOTING.md`](docs/en/TROUBLESHOOTING.md)**.

---

## 🆕 Novedades en v5.45

**“Quién emite de verdad” (5.45.1)** — los usuarios pausados automáticamente ya no quedan en LIVE para siempre.

**“De un vistazo” (5.45.0)** — notificaciones de Telegram rediseñadas.

- LIVE con portada, título, espectadores, hora de inicio, seguidores y calidad; OFFLINE con duración, visitantes y
  el balance de las grabaciones. El resto de avisos sigue el mismo diseño.

**“Cada respuesta traducida” (5.44.1)** — Telegram responde en el idioma de la interfaz.

- Unos 300 textos seguían llegando en alemán con la interfaz en inglés o español.

**“Línea a línea” (5.44.0)** — un repaso de todo el proyecto.

- **Seguridad:** la pantalla de estado al iniciar sesión podía ejecutar órdenes ajenas como root. Tras
  actualizar, ejecuta una vez `sudo bash tools/motd.sh --install`; la copia instalada no se renueva sola.
- Guardar la clave de Claude en el panel no hacía nada e indicaba éxito. Las copias de seguridad y varios
  botones fallaban en silencio. Ahora se muestra el motivo.
- `tools/deploy.sh` ya no revierte un bot que sirve TLS por sí mismo, y `/daily` paga una sola vez.
- Unas 110 respuestas están ahora traducidas también al inglés y al español.

## Novedades en v5.43

**“La llave encaja” (5.43.1)** — CrowdSec vuelve a reconocerse.

- Una clave puesta en el panel vale al instante. Si CrowdSec está en otro puerto habitual, el bot lo
  encuentra solo. Si la conexión falla, el panel dice el motivo real.
- Una petición a la página Brain podía llenar la memoria, y un número ilegible en los ajustes podía
  impedir el siguiente arranque. Ambas cosas están corregidas.

**“Entregado” (5.43.0)** — cada grabación terminada llega completa y una sola vez.

- Si falla una parte de la subida, el bot vuelve a enviar justo esa parte. Hasta ahora se perdía. Un
  corte de red puede durar hasta dos días, y un reinicio a medias no envía nada dos veces.
- Si varios grupos reciben la misma grabación, el bot la sube una sola vez. Con tres grupos son
  0,5 GB en lugar de 1,5 GB, con una décima parte de la memoria.
- Los vídeos aparecen en Telegram con vista previa y duración, no como un recuadro vacío con 0:00.
- Las sesiones unidas se reproducen a la velocidad correcta, aunque una parte ya lleve el chat
  incrustado.
- Nuevo en el panel, en «Operación»: subidas en espera con su motivo, enviar otra vez una grabación
  y descargar, enviar o borrar los archivos unidos.

## 🆕 Novedades en v5.42

**“Tras la puerta” (5.42.0)** — el bot encuentra los directos privados.

- Con una cuenta privada, TikTok responde a un desconocido siempre lo mismo, emita o no. El bot
  pregunta ahora también al servidor de salas, que sí conoce la diferencia, y avisa en Telegram.
  Vale también para los directos solo para amigos.
- Verlos y grabarlos solo es posible con las cookies de una cuenta de TikTok aceptada por el
  streamer. `/cookies` y el panel dicen si esa sesión es válida.
- La grabación está desactivada hasta que la actives en el panel, en «Directos restringidos»:
  grabar sin permiso del streamer puede ser delito (en Alemania, § 201 StGB).
- Los directos privados nunca van a la retransmisión, a Discord ni a la web.
- Para comprobarlo en el servidor: `venv/bin/python tools/zugang_mess.py --trackings`.

## 🆕 Novedades en v5.41

**“Claridad” (5.41.0)** — el estado de TikTok acierta, y `/userinfo` dice mucho más.

- El final de un directo se nota tras unos 50 segundos en lugar de dos a tres minutos, y un
  directo nuevo antes: con 40 seguimientos cada 40 segundos en lugar de cada 90.
- Los nombres que nunca han emitido ya no quedan en «desconocido». Si un nombre no existe o la
  cuenta es privada, lo dicen el panel, `/live` y `/track`.
- Si alguien cambia de nombre en TikTok, el seguimiento lo acompaña con todo lo que cuelga de él.
- `/userinfo` añade antigüedad aproximada de la cuenta, estado, regalos, horario, privacidad,
  derechos en el grupo y lo que el propio bot sabe de la persona.

## 🆕 Novedades en v5.40

**“Ficha” (5.40.0)** — `/userinfo` muestra el perfil de Telegram de una persona.

- Nombre, ID, nombre de usuario, bio, cumpleaños, canal propio, Premium, foto y, en grupos,
  el rol: lo que Telegram da al bot sobre esa persona.
- Se indica respondiendo a un mensaje, reenviando uno, compartiendo un contacto, con ID,
  `@nombre` o enlace, o con el botón «Elegir a una persona» en un chat privado.
- Telegram no da a un bot el ID de un `@nombre`. Entonces llegan nombre, bio y foto de la
  página pública, y la respuesta dice cómo obtener el resto.
- Solo quien figura en `ALLOWED_USER_IDS` o `ALLOWED_CHAT_IDS` puede consultar a otros.

## 🆕 Novedades en v5.39

**“Sin cortes” (5.39.0)** — las grabaciones ya no tienen huecos y el panel cabe en el móvil.

- El siguiente archivo ya está grabando antes de que termine el anterior. Hasta ahora
  faltaban de 4 a 5 segundos cada 28 minutos, y hasta 60 en las ventanas planificadas.
- Una grabación iniciada en el panel dura lo que has indicado y ya no termina cuando caduca
  la dirección de TikTok. Si la fuente se cuelga, continúa en un archivo nuevo.
- Al unir una sesión, los segundos repetidos solo aparecen una vez.
- En el móvil ya no se sale nada de la pantalla, tampoco en horizontal. El texto se lee,
  cada botón se puede pulsar y el iPhone ya no amplía al escribir.

## 🆕 Novedades en v5.38

**“Hora local” (5.38.0)** — muchas horas del panel aparecían en UTC, con una hora de
diferencia y dos en verano. Ahora vale siempre tu reloj, también en Año Nuevo y con el
cambio de hora.

- Las ventanas de grabación planificadas graban de verdad. Hasta ahora solo se guardaban.
- El informe diario y la copia de seguridad se ejecutan una sola vez al día y se recuperan
  tras un reinicio, igual que el resumen semanal en Discord.
- “Hoy”, las mejores horas, el objetivo de donaciones y el año fiscal usan la hora local.
- El aviso por muchos errores vuelve a contar una hora, no dos o tres.
- AZRAEL sabe qué día es y qué hora es.
- `ZEITZONE` fija la zona horaria. Sin ella vale la del servidor.

## 🆕 Novedades en v5.37

**“Voz propia” (5.37.0)** — ya nadie puede poner palabras en boca de AZRAEL. Hasta ahora
bastaba un nombre visible adecuado para que escribiera y dijera mensajes de odio en
nombre del canal o leyera sus instrucciones completas. Ahora todo se revisa antes de salir.

- Lo que el canal no toleraría a un espectador, tampoco lo dice AZRAEL: ni en el chat,
  ni con la voz, ni en la imagen de la emisión, ni en Discord.
- Los nombres ofensivos aparecen como “Zuschauer” (espectador); el odio del chat de
  TikTok no aparece.
- Si AZRAEL calla por eso, el panel muestra el motivo y el texto en moderación.
- Los avisos a Discord, ntfy, Pushover y webhooks dicen en el registro si no llegan.
- El panel y el overlay ya no cargan scripts ajenos.

**“Recién arrancado” (5.37.1)** — tras reiniciar el servidor, el bot callaba hasta una
hora, incluso con “disco lleno” o muchos errores. También faltaban clips, títulos y
respuestas en los primeros minutos. Ahora el primer aviso sale siempre de inmediato.

## 🆕 Novedades en v5.36

**“Reglas de la casa” (5.36.0)** — Kick, Twitch y YouTube se moderan igual, y el
filtro acierta con quien debe. De 144 líneas de chat inofensivas marcaba 64, ahora 6,
y detecta más de lo que de verdad tiene que irse.

- El odio lleva en todas partes a una expulsión temporal inmediata. La publicidad
  ajena recibe primero un aviso, y quien recibe el aviso tiene tiempo de reaccionar.
- Las infracciones desaparecen del chat. Se puede desactivar en el panel.
- AZRAEL ya no se responde a sí mismo y escribe cada respuesta una sola vez.
- La moderación sigue funcionando mientras la IA piensa.
- Si una plataforma rechaza algo, el registro y el panel dicen por qué.

**Actívala una vez tras actualizar:** los interruptores de la moderación nunca se
guardaban y volvían a “apagado” en cada reinicio. A partir de ahora se quedan.

## 🆕 Novedades en v5.35

**“Resistencia” (5.35.0)** — si falla la conexión con una plataforma, las demás
siguen emitiendo. Hasta ahora todo dependía de un único emisor, y un corte en
Twitch arrastraba también a Kick al cabo de medio minuto. Ahora cada destino se
reconecta solo, y el panel muestra, destino por destino, lo que llega de verdad.

- Tras un corte total de red la emisión vuelve en unos 5 segundos en vez de 25.
- Si Telegram no respondía, el aviso de LIVE llega más tarde, y la grabación ya no
  lo espera.
- El bot limpia ahora sus registros cada día por sí mismo. Hasta ahora los plazos
  del panel solo valían si alguien escribía `/cleanup`.
- Los historiales grandes cargan antes: con un año de datos la lista de seguimiento
  tarda 0,03 segundos en vez de 2.

**Antes de actualizar:** la primera pasada borra todas las filas de registro más
antiguas que su plazo. Para conservarlas, sube antes los plazos; véase el
[changelog](docs/CHANGELOG.md).

## 🆕 Novedades en v5.34

**“Sin cortes” (5.34.0)** — un reinicio ya no cuesta ninguna grabación. Lo que
está en marcha se cierra bien y se envía a todos los grupos y a Discord tras el
arranque; hasta ahora se cortaba de golpe, y el chat leía “OFFLINE” aunque el
streamer seguía en directo. Tras una caída vale lo mismo.

- Tras el arranque la emisión vuelve en unos 8 segundos en vez de 38, y la pausa
  24/7 en 5 en vez de 53.
- Se acabó el “OFFLINE” y “LIVE” alternos cuando solo se renueva la dirección del
  stream. Ocurría cada 28 minutos, más o menos.
- Discord anuncia ahora también el segundo directo de un streamer y muestra el
  resumen al final.
- Antes de reiniciar se ve qué grabaciones están en marcha.

## 🆕 Novedades en v5.33

**“Ensayo general” (5.33.0)** — una actualización ya no puede romper el bot en
silencio. Antes de escribir un solo archivo, la nueva versión arranca en una
carpeta aparte en este equipo: todos los módulos, la base de datos y una página del
panel. Si falla, todo queda como estaba, y el panel dice el motivo y, si falta un
paquete, la orden para instalarlo.

- Antes de instalar se ve qué ha cambiado y si las comprobaciones de GitHub han
  pasado. “Instalar de todos modos” vale solo para la versión cuyo resultado se
  mostró.
- Con el disco lleno, la versión anterior queda completa. Hasta ahora quedaba a
  medio reemplazar.
- “Revertir” retrocede paso a paso y dice antes a dónde. Si el bot no arranca,
  ayuda `python3 tools/zurueck.py`.
- El aviso de caída llega al momento y después, como máximo, cada 30 minutos.
  Hasta ahora llegaba con cada intento, es decir, cada diez segundos.

## 🆕 Novedades en v5.32

**“Pásalo” (5.32.0)** — un resultado de búsqueda llega a Telegram como clip.
Debajo de `/suche` hay un botón por resultado: el fragmento (minuto y medio desde
ese punto) llega al chat donde se preguntó, con el streamer, la fecha y la frase
encontrada. En el panel, el botón junto al vídeo envía el mismo clip a todos los
grupos de Telegram que siguen al streamer y dice si ha llegado.

- El corte es una copia, sin cargar ningún codificador junto a la emisión. Si el
  fragmento es demasiado grande para Telegram, se acorta en vez de empeorar.
- Como máximo salen dos clips a la vez. El mismo clip vuelve a un chat como pronto
  a los diez minutos.

## 🆕 Novedades en v5.31

**“Hallazgo” (5.31.0)** — “¿Quién dijo eso, y cuándo?” La vista general tiene
ahora una búsqueda en todas las grabaciones: lo que se dijo, lo que se escribió
en el chat y además notas, marcas y capítulos. Un clic en el resultado muestra el
vídeo desde ese punto, junto al texto del minuto y medio de alrededor. Lo mismo
existe como `/suche ‹palabras› [@nombre]` en Telegram y Discord.

- Varias palabras deben aparecer en el mismo minuto, «entre comillas»
  exactamente en ese orden. También valen partes de palabras.
- En reposo no cuesta nada: no hay ningún índice funcionando al lado; el texto ya
  existe en la transcripción de AZRAEL y en el registro del chat.
- Se puede buscar en todo lo grabado a partir de esta versión. La voz está
  incluida donde AZRAEL escucha en directo. Con `ARCHIVE_INDEX_ENABLED=1` el bot
  transcribe también las grabaciones anteriores, lo que consume CPU.
- Al borrar una grabación se borra también su texto.

## 🆕 Novedades en v5.30

**“A fuego lento” (5.30.0)** — la misma emisión con menos tiempo de cálculo, cada
cifra medida antes y después (núcleos de CPU):

| | antes | ahora |
|---|---|---|
| Retransmisión, diseño de estudio 1080p30 | 1,47 | 1,06 |
| Imagen de pausa con AZRAEL mientras la fuente emite | 0,37 | 0 |
| Navegador detrás del overlay HTML | 1,2 | 0,13 |

La interfaz dibujada es idéntica fotograma a fotograma. Solo una cosa cuesta
algo: el codificador usa `superfast` en lugar de `veryfast`, como máximo 0,13 dB
peor en las mediciones; quien no lo quiera pone `RESTREAM_X264_PRESET=veryfast`.
Encontrado y corregido al medir: si la fuente cambiaba entre vertical y
horizontal, la nueva imagen salía deformada.

## 🆕 Novedades en v5.29

**“Caso real” (5.29.0)** — con cada cambio, las pruebas corren ahora también
contra servidores MariaDB reales (10.11 y 11.8), que es lo que usa la
producción. El hallazgo más caro: ninguna herramienta del proyecto podía
restaurar la copia diaria de MariaDB. `tools/dbwiederher.py` crea ahora una base
de datos nueva junto a la que está en uso, muestra las filas y cambia a ella. La
importación ya no recorta valores en silencio y rechaza exportaciones
incompletas, y las clasificaciones ya no saltan cuando hay empate.

## 🆕 Novedades en v5.28

**“Inventario” (5.28.0)** — un análisis completo del programa: los mismos datos
contra SQLite **y** MariaDB, 57 respuestas rotas contra cada función que habla
con Twitch, YouTube y Kick, y el panel en el navegador. La producción funciona
con MariaDB y las pruebas corrían casi solo con SQLite; ahí estaban los
hallazgos más caros: la exportación de la base de datos se cortaba tras la
cabecera y cada copia de seguridad del sistema salía sin la memoria de la IA.
Además, una actualización fallida bloqueaba todas las siguientes hasta el
reinicio, un estado de error de las plataformas se leía como «sin directo, 0
espectadores», los anuncios programados se perdían si el bot se reiniciaba en su
minuto y la voz de AZRAEL ajustada en el panel no sobrevivía a un reinicio.
Cinco funciones nunca habían funcionado porque un `except` silencioso ocultaba
el error de programación que llevaban dentro.

## 🆕 Novedades en v5.27

**“Contraparte” (5.27.0)** — Telegram rechaza **entero** un mensaje HTML con un
solo `<` suelto o con más de 4096 caracteres, y el bot envía casi todo como
HTML. El fuzz de comandos de la 5.22 nunca pudo encontrarlo: su simulacro
aceptaba cualquier mensaje. `nc/tghtml.py` reproduce ahora la comprobación de
Telegram (tdlib `parse_html`: etiquetas permitidas, anidamiento, entidades,
longitud tras el análisis) y `_safe_send` comprueba antes. Lo que Telegram
rechazaría sale como texto plano, lo demasiado largo se divide y el origen
queda en ERROR — hasta ahora un aviso de directo con “<3” en el título acababa
en una línea de advertencia y no llegaba. Además, dos orígenes: `/diag` metía
textos de error y rutas sin escapar en su tabla, y `/logs` medía el texto antes
de escaparlo.

## 🆕 Novedades en v5.26

**“Contraprueba” (5.26.0)** — dos sitios que decían lo contrario de lo que hace
el código. Desde B120, `brain/test_m6.py` esperaba que la reserva en la nube no
respondiera; solo pasaba sin red y por eso no corría en ninguna CI. Ahora
comprueba la cadena de IA con un simulacro en ambos sentidos, y la CI lo ejecuta
junto con `test_bughunt`. Y las respuestas 503 marcadas como “temporales”
también cubrían errores reales: el inicio del restream y de Kick llamaba a
**cualquier** `RuntimeError` “bucle de eventos no listo”, el panel se tragaba el
mensaje y aconsejaba esperar. Ahora solo el bucle que arranca se llama así; la
comprobación del stream y la consulta de perfil separan 503 (arranque), 504
(plazo), 502 (contraparte) y 500 (error del programa), y los 503 transitorios
quedan en INFO tras un reinicio en vez de en el registro de errores.

## 🆕 Novedades en v5.25

**“Claridad” (5.25.0)** — el panel está completo en inglés y español. Sus vistas
se generan como plantillas literales de varias líneas, y el extractor de
traducciones solo las leía en una línea: botones, cabeceras y avisos seguían en
alemán en la interfaz inglesa. Un analizador propio encuentra ahora 647 textos
más (2789 entradas por idioma). Además, una herramienta de medición para el caso
“en directo, pero sin dirección de stream”: `tools/livedetail_mess.py` consulta
tres vías de TikTok por seguimiento y comprueba con ffprobe cada dirección que
encuentra. Primer resultado: `/api/live/detail/`, que yt-dlp llama justo en este
caso, está desactivado por TikTok (HTTP 400, “live detail API is deprecated”).
En el servidor: `venv/bin/python tools/livedetail_mess.py --trackings`.

## 🆕 Novedades en v5.24

**“Medios propios” (5.24.0)** — seguridad antes que velocidad. Tres fallos en
orjson (10 de diciembre: use-after-free y caché de claves en `loads()`,
desbordamiento de búfer en `dumps()`) no tienen versión corregida, así que el
panel lee y escribe JSON con la biblioteca estándar, y discord.py también,
aunque orjson siga instalado. Nada se relaja: NaN, 1e400, sustitutos sueltos y
anidamiento excesivo siguen siendo un 400. filelock pasa a 4.3.0 como mínimo
(30 fallos en 4.2.5). Nuevo: **estado de paquetes** — la función de
actualización no ejecuta pip, así que el bot avisa al arrancar y en el
autodiagnóstico de cada paquete por debajo de su mínimo, con el comando que lo
arregla.

**“Propietario” (5.24.1)** — ese comando falló al operador con “Permission
denied”: en su venv había paquetes instalados en su día como root. El arreglo
se ejecuta ahora como el usuario del servicio y, si hay algo ajeno en la venv,
se la devuelve antes con `chown`. `update.sh` ejecuta pip como propietario de la
venv y no como quien lo lanza — `sudo bash tools/update.sh` había creado
justamente esos paquetes de root.

## 🆕 Novedades en v5.23

**“Respuesta” (5.23.0)** — la mitad de Discord de la búsqueda de errores en los
comandos. Los 41 comandos propios corrieron contra simulaciones que rechazan
como Discord, y diecisiete decían algo falso: `/kick` y `/ban` con un motivo
largo actuaban y luego decían “error”, un motivo largo en `/warn` rompía
`/warnings` para siempre, un color erróneo creaba el rol sin color en
silencio, `/clips` nunca encontraba clips de nombres con punto, y `/untrack`,
`/unfollow` y `/clearwarns` anunciaban éxito sin nada que terminar. Ahora se
comprueba antes del primer efecto, la asignación de roles dice antes por qué no
funciona, y `/event` rechaza fechas pasadas, demasiado lejanas o sin título.

## 🆕 Novedades en v5.22

**“Comandos” (5.22.0)** — la búsqueda de errores de las dos últimas versiones,
ahora en los comandos. 609 llamadas a 29 comandos de Telegram con argumentos
hostiles pasaron sin una sola excepción — el hallazgo fue una respuesta
*amable*: `/track -1` decía “seguimiento activo”, `/bulkadd` aceptaba `x` y 40
dígitos. Ahora `/track`, `/track_exact` y `/bulkadd` solo aceptan nombres que
TikTok puede asignar, y `/bulkadd` nombra los rechazados. `/timeout` y `/purge`
de Discord llevan sus límites en la firma (como máximo 28 días y 100 mensajes),
y el módulo de aprendizaje escribe su estado de forma atómica.

**“Límite” (5.21.0)** — solo se borra lo que mostró la vista previa, y ningún
número tumba ya una ruta. Tres botones de borrado del panel — retención de
mantenimiento, limpieza de almacenamiento y archivos huérfanos — recalculaban
al pulsar y se llevaban lo que coincidía *en ese momento*; ahora devuelven la
lista de su vista previa, y lo que apareció después se queda y se informa como
“no confirmado”. Ambas retenciones borran con un único bucle (archivo, luego
fila, confirmado por archivo, se detiene al primer error de base de datos), y
una base de datos ilegible significa 503 en lugar de “0 coincidencias”. Además,
la clase vecina de 5.20: un número en la ruta por encima de 2⁶³ era un 500 en
33 rutas, ahora 404; `"²"` contaba como dígito en 38 sitios — uno de ellos antes
de cualquier inicio de sesión, en la cookie del PIN.

**“Entrada” (5.20.0)** — los errores de entrada son 400, nunca 500. Una
búsqueda de fallos en todas las rutas de escritura del panel encontró 74 que
morían con un cuerpo que no es un objeto JSON, y unas 40 que morían con un
campo de tipo equivocado — cada vez un 500 con línea ERROR. Un cerrojo delante
de cada ruta de escritura rechaza ahora listas, textos, números, JSON roto y
NaN/Infinity, y `nc/koerper.py` lee los campos de forma estricta: la respuesta
nombra el campo y el motivo. Pesaban más dos puntos que no fallaban: la
retención por reglas leía «abc» o un campo vacío como «sin límite de edad» y al
aplicarla habría borrado toda grabación sin marcar, y el JSON roto pasaba en
algunas rutas como actualización vacía. Ahora solo se borra la cantidad que
mostró la vista previa; si la regla abarca más, el servidor responde 409 y no
borra nada.

**“Cambio” (5.19.0)** — la figura de AZRAEL con un botón. En la vista
general (centro de control) aparece en la cabecera de *SENDUNG · LIVE* el botón
«Activar avatar 3D» / «Desactivar avatar 3D». El cambio actúa al instante y no
interrumpe nada: el nuevo juego de imágenes se cambia dentro del escritor en
marcha entre dos imágenes, y la FIFO hacia el emisor sigue abierta. La
elección se guarda en los ajustes del panel (`AVATAR_FIGUR`), así sobrevive a
cada reinicio. Si a la figura le falta el bucle de reposo, el servidor la
rechaza y nombra el comando que la genera; una línea `RESTREAM_AVATAR_*` en el
`.env` que anula la figura la nombra el panel.

**“Forma” (5.18.0)** — AZRAEL como figura 3D, construida en casa. Sin
plantilla ni modelo ajeno: se genera a partir de código y se entrega en un
formato de avatar abierto, `assets/azrael3d/azrael.vrm` (VRM 1.0 con esqueleto,
formas de boca y parpadeo como morph targets; se carga en VSeeFace, Warudo o
VMagicMirror). Los bucles de la emisión se renderizan **a partir de ese
archivo** — reposo, habla en vocales, AFK como postura — con los mismos nombres
y medidas que la figura 2D. `AVATAR_FIGUR=3d` cambia de figura, la opción por
defecto sigue siendo `2d`; el nivel de la boca, la imagen de pausa y el relleno
funcionan igual. `python3 tools/vrm.py archivo.vrm` comprueba cualquier figura.

**“Labios” (5.17.0)** — la boca de AZRAEL sigue lo que realmente se oye.
Con voz (`RESTREAM_TTS=1`) el bot mide el nivel del audio que entra en la
emisión y abre la boca en tres pasos; las pausas entre palabras la cierran.
Sin voz, la boca pronuncia la línea grabada en la imagen: las vocales la abren,
m/b/p cierran los labios, y se detiene cuando la línea sale de la imagen. El
cuerpo mantiene su movimiento de reposo y solo cambia la boca
(`assets/azrael/mund.png`, generado a partir del bucle de reposo incluido).
Los tonos de aviso y de prueba ya no abren la boca. `AVATAR_MUND=schleife`
recupera el antiguo bucle de habla.

**“Intercambio” (5.16.0)** — cuatro piezas sustituidas, cada una con vuelta
atrás. El chat de YouTube llega como **flujo** en lugar de una consulta cada
pocos segundos. YouTube cierra cada conexión tras unos diez segundos, así que un
ritmo reparte la cuota restante hasta la medianoche del Pacífico, y el chat
sigue legible todo el día en lugar de quedarse sordo a las dos horas. La transcripción usa **Parakeet**
(Whisper toma el relevo sin el paquete o ante un fallo), AZRAEL puede hablar
con **Kokoro** (Piper ante cualquier fallo) y el instalador conoce el modelo
MoE **Qwen3.5-35B-A3B** — por defecto a partir de unos 29 GB de RAM, sin
desplazar un modelo que ya esté instalado. `tools/modellmessung.py` mide los
cambios en tu propia máquina antes de cambiar.

**“Señal” (5.15.0)** — la vista general como sala de situación: una red de
fuente, usuarios, puente de emisión, plataformas, AZRAEL y vigilantes en la
que solo se mueven las aristas por las que ahora fluyen datos; una matriz de
estado con los últimos 30 minutos de cada pestaña (el peor estado de cada
minuto); y «Emisión · en vivo» con espectadores de las tres plataformas, chat
por minuto, tasa de respuesta de AZRAEL y la latencia del bot. Una línea de
comprobación dice cuántas fuentes se leyeron y cuáles no. Además, el tema
**Signal** — naranja sobre negro con barras de título rellenas. En el móvil la
vista general ya no queda vacía debajo del panel de software.

**“Igualdad” (5.14.0)** — Twitch y YouTube pueden lo mismo que Kick: el
título vivo y el título de pausa se ponen en las tres plataformas (YouTube como
mucho cada 30 minutos, por la cuota), la curva de espectadores cuenta las tres,
y AZRAEL responde preguntas, modera y recorta los picos del chat en todos los
chats. Los Super Chats, Super Stickers y nuevos miembros de YouTube reciben
overlay y agradecimiento. Tres vigilantes nuevos dicen **quién** ocupa los
núcleos, **dónde** se dirigieron a AZRAEL sin respuesta y **qué** plataforma
rechaza el título o el recuento de espectadores — cada uno con su remedio.

---

## 🆕 Novedades en v5.13

**“Señal de vida” (5.13.1)** — AZRAEL se mueve durante la pausa y habla
cuando responde; las preguntas del público en Kick, Twitch y YouTube vuelven a
tener prioridad sobre los comentarios automáticos. El autodiagnóstico solo
informa de lo que está atascado ahora, y una negativa del modelo nunca vuelve a
ser el título del canal.

**“Guardia nocturna” (5.13.0)** — el restream puede emitir las 24 horas
(`RESTREAM_DAUERSENDUNG=1`): si ninguno de los usuarios seguidos está en
directo, emite una imagen de pausa hasta que el siguiente entre en directo — en
modo estándar y de texto, con todos los overlays. Si vuelve el mismo usuario, el
puente de emisión cambia sin corte; otro usuario toma el relevo tras una breve
reconexión. La imagen de pausa es AZRAEL; una propia se sube en el panel
(Restream › “Emisión 24/7 — imagen de pausa”) y entra al instante en cada
emisión en curso. Además vuelven las pistas de audio: las grabaciones con una
cabecera AAC ilegible se reparan en lugar de subirse con silencio; el archivo
existente con `python3 tools/tonspur_reparieren.py recordings/`.

---

## 🆕 Novedades en v5.9

**“Pupitre”** — una elección de IA, varias plazas, respuestas que dicen su origen:

- **Una elección de IA para todo:** Local, Free o Auto en la cabina de IA;
  vale para el panel, Telegram y AZRAEL en el stream. «Local» es solo el
  modelo del servidor, sin paso silencioso a la nube.
- **Cada respuesta dice de dónde viene:** distintivo local / free / Claude en
  el panel; en Telegram va en el pie.
- **Varias plazas de inferencia:** hasta cuatro respuestas a la vez
  (`LLM_PLAETZE`); `/brain` espera una plaza libre en lugar de «slot
  ocupado». Ya no hay tope por hora por defecto, y la nube no espera detrás
  de la plaza local.
- **Telegram:** AZRAEL responde a las respuestas (también sin Redis y en
  grupos con temas); una respuesta a `/brain` vuelve al brain.
- **Emoji en color en el chat del restream:** Chromium dibuja el cuadro de chat
  en lugar de ffmpeg; en las grabaciones los emoji se leen en un color (`update.sh`
  instala las fuentes).
- **Los usuarios seguidos desde Telegram y Discord** entran solos en la lista
  automática del restream (Kick, YouTube, Twitch); los borrados en el panel no vuelven.

## 🆕 Novedades en v5.8

**“Rebusca”** — caza de errores con seguridad, limpieza, reducción del monolito:

- **Sin pérdida de datos con la base bloqueada:** “añadir horario” y la
  configuración de marketing, noticias, co-host, radar de momentos y tono de
  aviso leían con tolerancia y volvían a escribir — una base bloqueada borraba
  todos los demás horarios. Ahora se lee de forma estricta y se escribe bajo bloqueo.
- **`build/` acotado:** cada ciclo de evolución guardaba una copia completa del
  monolito (unos 2 GB al año, en cada copia de seguridad) — ahora como mucho 20.
- **El resumen ya no va a Telegram:** el vídeo “Highlights & Memes” tras cada
  grabación va solo a Discord — a Telegram solo con `MEME_REEL_TELEGRAM=1`.
- **Limpieza:** 27 reenvíos muertos y un módulo muerto eliminados;
  lista de bloqueos y ataques SSH a `nc/abwehrlage.py`. `bot.py` se redujo de 27.956 a 27.322.

## 🆕 Novedades en v5.7

**“Caja de herramientas”** — gestionar servidores MCP en el panel:

- **Pestaña “09 MCP”:** crear, editar, activar y borrar servidores. El token se
  queda en el servidor — no aparece en ninguna respuesta ni en ningún registro.
- **Prueba de conexión** con un handshake MCP real (Streamable HTTP, JSON y
  SSE): protocolo, nombre del servidor y lista de herramientas — o el motivo
  con su solución.
- **Exportación** como `mcp_server.json`, con token solo tras confirmar.

## 🆕 Novedades en v5.6

**“Barrido”** — caza de errores, limpieza, reducción del monolito:

- **Consulta IA del panel reparada:** con MariaDB fallaban cuatro de seis
  consultas de reglas (funciones de fecha de SQLite); cada consulta tiene ahora
  un plazo de 15 s y un tope de filas que también vale con un `LIMIT` interno.
- **Limpiar cookies:** botón en la comprobación de cookies de la pestaña
  Sistema — primero vista previa, luego confirmación; quita cookies caducadas y
  variantes de dominio que el bot no envía. Copia de seguridad, permisos 0600,
  la sesión se conserva.
- **Trabajadores sin vueltas en vacío:** tras un arranque fallido, yt-dlp y
  Piper esperan diez minutos en lugar de reintentarlo en cada llamada.
- **`--selfcheck` muestra el diagnóstico** de una base de datos ilegible en
  lugar de morir en el informe.
- **Monolito:** `bot.py` 28.831 → 27.954 líneas; las estadísticas de la web y
  el resumen diario viven en `nc/`.

## 🆕 Novedades en v5.5

**“Voz”** — AZRAEL habla con su persona a través del Qwen3-14B local:

- **Vinculado, no adivinado:** `AZRAEL_LLM=lokal` (por defecto si llama-server
  está instalado) — sin Claude delante ni cambio silencioso a la nube. Si Qwen
  no responde, AZRAEL calla y el registro dice por qué.
- **La persona llega a todas partes:** Telegram, Discord y `!ask` no la recibían.
  Ahora todos los caminos empiezan con la misma persona del panel.
- **Más rápido en CPU:** caché de prompt con las partes fijas delante — la
  persona se lee una vez, no en cada mensaje.
- **Prioridad:** las conversaciones esperan el turno y adelantan a las
  reacciones; la iniciativa propia se descarta si hay cola. `/healthz` muestra quién responde.

## 🆕 Novedades en v5.4

**“Llavero”** — para que la grabación y el restream lleguen a la dirección del stream:

- **Cookies desde el móvil:** exportación de Cookie-Editor en JSON, Netscape
  **o** cadena de cabecera; pégala en el panel o **elige un archivo**, o envía
  el archivo por Telegram con el texto `/cookies` (el mensaje se borra después).
  Chrome para Android no puede exportar; Firefox para Android con Cookie-Editor sí.
- **Directos +18 con su nombre:** se reconoce el código 4003110 de TikTok — el
  aviso dice que falta una cuenta con sesión iniciada y edad verificada.
- **El yt-dlp correcto:** el bot pone su venv al principio del PATH, avisa de la
  antigüedad y de curl_cffi ausente, y `update.sh` mantiene yt-dlp y streamlink al día.

## 🆕 Novedades en v5.1

**“Oído fino”** — LLM local y los hallazgos del registro de producción del 11/11:
ik_llama.cpp con Qwen3-14B-Uncensored en lugar de llama.cpp (`tools/ikllama.sh`
desinstala primero un llama.cpp existente; instalador y `update.sh --ik-llama`
usan la misma herramienta; probar antes `bash tools/ikllama.sh --dry-run`),
Qwen3 sin modo de pensamiento, la cola de comprobaciones en directo ya no se
atasca, el cambio de modelo de Whisper comprueba la memoria (el salto a 4,5 GB
venía de `medium`, no de una fuga), y la vista de situación muestra colas de
codificación y subida, grabación a Discord, navegador del overlay, túnel, chat
de Kick y meta de donaciones.

## 🆕 Novedades en v5.0

**“Compás”** — una caza profunda de errores en todas las áreas, 60 hallazgos
corregidos, cada uno con contrato y prueba de mutación: restream estable (el
vigilante ya no mata al emisor sano bajo carga de disco), suavizado de marcas
de tiempo en grabación y restream, cola de codificación, un tema de Telegram
por usuario, la grabación completa en partes a Discord, AZRAEL con contexto del
cerebro, chat de Kick por Centrifugo, `/spenden`, una sola meta de donaciones y
protección CSRF en el panel.

## 🆕 Novedades en v4.6

**“Centro de control”** — todo configurable, todo vigilado: ajustes en el panel
guardados en la base de datos, mudanza de SQLite a MariaDB en un paso con
recuento, Prometheus y Grafana completos con 16 reglas de alerta, el 14.º
vigilante para la base de datos, un mapa de situación redibujado y `update.sh`
que pregunta por lo que falta. **Parche 4.6.1:** detrás del nginx del
instalador el panel estaba abierto sin inicio de sesión; once fallos corregidos. **Parche 4.6.2:** la mudanza a MariaDB lleva el diario fiscal y el archivo. **Parche 4.6.3:** MariaDB compara byte a byte como SQLite. **Parche 4.6.4:** cookies seguras tras el proxy HTTPS. **Parche 4.6.5:** los directos de suscriptores/18+ se reconocen, un restream oscuro se notifica y Kick busca su clúster Pusher. **Parche 4.6.6:** un restream cuya fuente envía datos sin imagen conmutable ya no se queda en silencio en la pantalla de pausa. **Parche 4.6.7:** el mapa de situación es una pantalla de radar con barrido, persistencia, módulos de cristal y paquetes de datos. **Parche 4.6.8:** Kick solo prueba clústeres Pusher reales, el estado del restream ya no bloquea el bucle y sin avalancha de registros del resolvedor. **Parche 4.6.9:** el chat de TikTok aparece ahora también en las grabaciones (incrustado o como pista de subtítulos, `AUFNAHME_CHAT`). **Parche 4.6.10:** un restream sin imagen de origen cambia a un destino con imagen, el director de hype monta los memes y los clips llevan el chat. **Parche 4.6.11:** en modo HTML vuelven a llegar la imagen y el sonido de la fuente. **Parche 4.6.12:** caza profunda de errores — la búsqueda de clúster de Kick tras un cambio de clave, una sala cerrada termina con el directo, el chat de la grabación termina con ella, sin chat doble en los clips y las categorías 🎯 ajenas en Discord no se tocan. **Parche 4.6.13:** el montaje de memes respeta la ventana de subida y el diario fiscal comprueba tipo de cambio e importe original. **Parche 4.6.14:** el chat de una grabación guardada al detener se incorpora al archivo en el siguiente arranque en lugar de quedar al lado como `.ass`. **Parche 4.6.15:** los `.ass` antiguos se recogen e incorporan al arrancar; las donaciones registradas en el panel cuentan para la meta del overlay. **Parche 4.6.16:** «sin URL de origen reproducible» indica en el panel también por qué no funcionó el paso directo. **Parche 4.6.17:** subidas a Telegram para seguimientos de Discord, la subida ya no espera al chat, el paso directo prueba streamlink y Kick prueba claves conocidas. **Parche 4.6.18:** un solo tema de subidas en Telegram en lugar de temas @nombre (los antiguos se vuelven a subir y luego se borran), un solo canal de clips en Discord en lugar de áreas 🎯, y los seguimientos del panel van a Telegram. **Parche 4.6.19:** al publicar un enlace de YouTube o TikTok en Telegram o Discord, el bot responde con el vídeo. **Parche 4.6.20:** el overlay HTML mantiene abierto un Chromium por restream en lugar de arrancar uno nuevo por imagen: unas once veces menos CPU. **Parche 4.6.21:** el chat de Kick vuelve a funcionar: Kick pasó de Pusher a Centrifugo y el bot lo sigue. **Parche 4.6.22:** `/spenden` en Telegram y Discord: PayPal, direcciones cripto y meta de donaciones. **Parche 4.6.23:** una sola meta de donaciones para la web, el overlay, la imagen del stream y `/spenden`.
Todas las oleadas en
**[`docs/CHANGELOG.md`](docs/CHANGELOG.md)**.

---

## 📊 Estado del proyecto

| | |
|---|---|
| Versión actual | **5.45.1** — “Quién emite de verdad” (2027.01) |
| Rutas Flask | 397 (34 en `bot.py` · 363 en `nc/routes/`) |
| Comandos de Discord | 67 |
| Agentes vigilantes | 19 |
| Variables de configuración | ~659 |
| Idiomas | alemán (origen), inglés, español |

---

## 💸 Apoyar

NIGHTCRAWLER y Azrael Sentinel se alojan por cuenta propia, sin publicidad y
sin patrocinador. El servidor, el túnel VPS, el almacenamiento y el cálculo de
la IA cuestan dinero real cada mes.

| Vía | Dirección |
|---|---|
| **PayPal** | [`paypal@voice4you.org`](https://www.paypal.com/donate/?business=paypal%40voice4you.org&currency_code=EUR&item_name=Azrael%20Sentinel%20-%20Betrieb) |

Las direcciones cripto y la meta de donaciones están en la web; en el chat el
bot lo muestra todo con **`/spenden`** (Telegram y Discord).

---

## 📄 Licencia

**GNU General Public License v3.0 o posterior** — texto completo en
**[`LICENSE`](LICENSE)**. Contribuciones: **[`docs/en/CONTRIBUTING.md`](docs/en/CONTRIBUTING.md)** ·
comunidad en **[Discord](https://discord.gg/psvnxm7tSV)** · **[lafap.de](https://lafap.de)**.

<div align="center">

**NIGHTCRAWLER v5.0.0 · “Compás”**

</div>
