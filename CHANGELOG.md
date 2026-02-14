# Changelog

Todos los cambios notables en este proyecto serán documentados en este archivo.

El formato se basa en [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
y este proyecto adhiere a [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-02-14

### Añadido
- Dashboard principal con índices de mercado (SPY, QQQ, DIA, VIX)
- Gestión completa de empresas (agregar, eliminar, listar)
- Sistema de búsqueda de empresas por símbolo bursátil
- Carga automática de **1 año de datos históricos** al agregar empresa
- Vista dedicada de detalles de empresa con:
  - Gráfico interactivo de precios (Plotly)
  - Panel de noticias recientes
  - Información de la empresa (sector, industria, exchange)
- Sistema de alertas:
  - Alertas de precio subiendo
  - Alertas de precio bajando
  - Alertas de pico de volumen
- Gestión de noticias:
  - Filtrado por guardadas/todas
  - Análisis de sentimiento (positivo/negativo/neutral)
  - Actualización automática de noticias
- Tema adaptable:
  - Modo Light/Dark
  - Detección automática según preferencias del sistema
  - Persistencia en localStorage
  - Gráficos adaptativos al tema
- Integración con APIs:
  - Finnhub (principal, con fallback)
  - yfinance (fallback automático)
- Base de datos SQLite con modelos:
  - Company (empresas)
  - StockPrice (precios históricos)
  - Alert (alertas)
  - News (noticias)
  - Watchlist (listas de vigilancia)
  - MarketOverview (datos del mercado)

### Características Técnicas
- Backend Flask con SQLAlchemy ORM
- Frontend Vue 3 (sin compilación, CDN)
- Tailwind CSS para estilos
- Axios para comunicación HTTP
- Plotly.js para gráficos
- Font Awesome para iconos
- CORS habilitado
- Estructura modular y escalable

### Documentación
- README.md completo con instrucciones
- Guía de contribución (CONTRIBUTING.md)
- Licencia MIT
- Ejemplo de variables de entorno (.env.example)
- Script de seed para datos de prueba

---

## Notas de Versión

### Versión 1.0.0 - Release Inicial
Esta es la versión inicial de StockTracker. Incluye todas las funcionalidades core necesarias para:
- Monitorear empresas cotizadas
- Visualizar datos históricos
- Gestionar alertas de precio
- Consumir noticias financieras

#### Requisitos Cumplidos
✅ Vista de gráfico con 1 año de datos históricos
✅ Panel de noticias en vista dedicada
✅ Tema light/dark adaptativo
✅ Carga automática de 1 año de datos al agregar empresa
✅ Gestión completa de alertas
✅ Dashboard con índices de mercado
✅ Código limpio y documentado
✅ Estructura lista para GitHub

#### Cambios Realizados en Última Actualización (14 Feb 2026)
- Eliminación del modal de detalles → nueva ruta `/company/<id>`
- Implementación de vista dedicada con layout de 2 columnas (gráfico + noticias)
- Soporte completo de tema light/dark en nueva vista
- Gráficos adaptativos al tema activo
- Carga de 1 año de datos históricos en agregar empresa
- Script seed_prices.py para generación de datos de prueba

---

## Próximas Mejoras Planeadas (v1.1+)

- [ ] Autenticación de usuarios
- [ ] Notificaciones por email
- [ ] Exportación de datos (CSV, Excel)
- [ ] Análisis técnico avanzado (RSI, MACD, Bollinger)
- [ ] Comparación entre empresas
- [ ] Portfolio tracking con P&L
- [ ] WebSockets para datos en tiempo real
- [ ] Tests automatizados
- [ ] API REST documentada (Swagger)
- [ ] Caché Redis para mejor rendimiento

---

Formato: [Date] - [Author]
