# Playwright vs Selenium - Medium Scraper

## ✅ Instalación Completada

Se ha creado exitosamente `medium_scraper_playwright.py` con las siguientes mejoras:

### Mejoras Clave

1. **🚀 Rendimiento Mejorado**
   - Playwright es nativo y más rápido que Selenium
   - Mejor manejo de contenido dinámico con esperas inteligentes
   - Uso de `wait_for_load_state('networkidle')` para detectar cuando la página termina de cargar

2. **💾 Sesión Persistente**
   - Usa `launch_persistent_context` para mantener login entre ejecuciones
   - No necesitas volver a iniciar sesión cada vez
   - Perfil guardado en `playwright_profile/`

3. **🎯 Scraping Optimizado**
   - Detección automática de cuando no hay más artículos
   - Estrategia de scroll mejorada para lazy-loading
   - Menos tiempo de espera innecesario

## Uso

### Opción 1: Interactivo
```bash
python medium_scraper_playwright.py
```

### Opción 2: Con argumentos CLI
```bash
# Scrapear 10 artículos del usuario "coachtony"
python medium_scraper_playwright.py coachtony 10

# Scrapear TODOS los artículos
python medium_scraper_playwright.py username
```

## Comparación de Rendimiento

| Característica | Selenium (original) | Playwright (nuevo) |
|----------------|---------------------|-------------------|
| Velocidad | ⭐⭐ | ⭐⭐⭐⭐⭐ |
| Manejo de lazy-load | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| Sesión persistente | ✅ | ✅ |
| Detección de fin | Manual (timeouts) | Automática |
| Esperas | Fijas (sleep) | Inteligentes (networkidle) |

## Archivos Generados

- **HTML Output**: `articles_{username}_playwright.html`
- **Debug**: `debug.html` (para troubleshooting)
- **Perfil**: `playwright_profile/` (sesión guardada)

## Notas Importantes

1. **Primera ejecución**: El navegador se abrirá y tendrás 10 segundos para hacer login si es necesario
2. **Ejecuciones posteriores**: La sesión se mantiene, no necesitas volver a hacer login
3. **Velocidad**: Notarás una mejora significativa especialmente al scrapear 20+ artículos

## Troubleshooting

Si encuentras problemas:
1. Verifica que Playwright esté instalado: `pip list | grep playwright`
2. Verifica que Chromium esté instalado: `playwright install chromium`
3. Revisa `debug.html` para ver el contenido de la página
