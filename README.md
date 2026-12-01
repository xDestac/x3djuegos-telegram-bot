# Bot de Telegram RSS para 3DJuegos (`@x3Djuegos`)

Lee el feed RSS de 3DJuegos (`https://www.3djuegos.com/universo/rss/rss.php`) cada 15 minutos mediante GitHub Actions y publica las noticias nuevas en el canal `@x3Djuegos` con previsualización grande y Vista Rápida automática de Telegram.

## Configuración rápida en GitHub

1. **Crea el bot en Telegram:**
   - Habla con `@BotFather`, ejecuta `/newbot` y copia el token.
   - Añade el bot como **administrador** del canal `@x3Djuegos` con permiso para **publicar mensajes**.

2. **Sube este proyecto a un repositorio privado en GitHub.**

3. **Configura los Secrets en GitHub:**
   Ve a `Settings → Secrets and variables → Actions → New repository secret` y añade:
   - `TELEGRAM_BOT_TOKEN`: el token de `@BotFather` *(obligatorio)*.
   - `TELEGRAM_CHAT_ID`: `@x3Djuegos` *(opcional; si no lo pones, usa `@x3Djuegos` por defecto)*.
   - `RSS_URL`: `https://www.3djuegos.com/universo/rss/rss.php` *(opcional; si no lo pones, usa esa URL por defecto)*.

4. **Prueba manual:**
   Ve a la pestaña **Actions → Publicar RSS 3DJuegos en Telegram → Run workflow**.
   - En la **primera ejecución**, el bot publicará solo la **última noticia** y marcará las anteriores como vistas en `historial.json` para no inundar el canal.
   - A partir de ahí, se ejecutará automáticamente cada 15 minutos.
