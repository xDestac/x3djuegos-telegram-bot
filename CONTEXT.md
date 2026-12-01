# Contexto del proyecto: Bot RSS 3DJuegos → Telegram

- **Repositorio público en GitHub:** `https://github.com/xDestac/x3djuegos-telegram-bot` (Actions ilimitado)
- **Carpeta local:** `C:\Users\Julian\.gemini\antigravity\scratch\x3djuegos-telegram-bot`
- **Canal de Telegram:** `@x3Djuegos` (`https://t.me/x3Djuegos`), con grupo de comentarios vinculado («Dejar un comentario» automático).
- **Feed RSS:** `https://www.3djuegos.com/universo/rss/rss.php`
- **Despliegue:** GitHub Actions (`.github/workflows/rss_bot.yml`) cada 15 minutos (`*/15 * * * *`) + ejecución manual (`workflow_dispatch`).
- **Secret configurado en GitHub:** `TELEGRAM_BOT_TOKEN` (los opcionales `TELEGRAM_CHAT_ID` y `RSS_URL` usan los valores por defecto en `bot.py`).
- **Formato de publicación:** `{título}\n{enlace}` con `link_preview_options` (`prefer_large_media: True`, `show_above_text: False`) para mostrar la previsualización grande y `⚡ VISTA RÁPIDA` en artículos de 3DJuegos.
- **Estado anti-duplicados:** `historial.json` (actualizado automáticamente por GitHub Actions con `git commit` cuando hay novedades).
