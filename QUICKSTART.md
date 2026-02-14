# 🚀 Quick Start Guide

Una guía rápida para empezar con StockTracker en 5 minutos.

## ⚡ Setup Rápido

```bash
# 1. Clonar y entrar
git clone https://github.com/tu-usuario/StockTrackerKimi.git
cd StockTrackerKimi

# 2. Crear entorno virtual
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. Instalar y ejecutar
pip install -r requirements.txt
python app.py
```

✅ Aplicación en: `http://localhost:5000`

## 📊 Primeros Pasos

1. **Agregar Empresa**
   - Haz clic en "Añadir Empresa"
   - Busca símbolo (AAPL, GOOGL, MSFT, TSLA...)
   - Se cargan automáticamente 1 año de datos

2. **Ver Detalles**
   - Haz clic en "Detalles" en cualquier empresa
   - Verás gráfico de 365 días + noticias

3. **Crear Alerta**
   - Ve a "Alertas" → "Nueva Alerta"
   - Selecciona empresa y precio objetivo
   - ¡Listo! Recibirás notificaciones

## 🔑 Variables de Entorno (Opcional)

```bash
export FINNHUB_API_KEY="tu_clave_aqui"
```

Sin clave, usa yfinance automáticamente.

## 📁 Estructura Clave

```
StockTrackerKimi/
├── app.py              # Backend Flask
├── models.py           # Base de datos
├── services.py         # APIs de datos
├── templates/          # HTML
│   ├── index.html      # Dashboard
│   └── company.html    # Detalles empresa
└── static/
    ├── css/styles.css  # Estilos
    └── js/app.js       # Lógica Vue3
```

## 🛠️ Comandos Útiles

```bash
# Ejecutar servidor
python app.py

# Generar datos de prueba
python seed_prices.py

# Ver base de datos
python -c "from models import *; from app import app, db; app.app_context().push(); companies = Company.query.all(); print(f'Empresas: {len(companies)}')"

# Limpiar BD
rm instance/tracker.db
```

## 🎨 Temas

- **Light/Dark automático**: Detecta preferencias del sistema
- **Toggle manual**: Botón sol/luna en navbar
- **Persistente**: Se guarda en localStorage

## 📱 Responsive

- Desktop: Vista de 3 columnas
- Tablet: Ajusta a 2 columnas
- Mobile: Stack vertical

## 🔐 Seguridad

En producción:
```bash
export SECRET_KEY="una-clave-aleatoria-fuerte"
export FLASK_ENV="production"
```

## 💡 Tips

- **Gráfico lento**: Reduce días de datos
- **API limitada**: Usa yfinance como fallback
- **BD corrupta**: `rm instance/tracker.db` + restart
- **Caché**: Limpiar con F12 → Application → Clear

## 📞 Ayuda

- 📖 Lee [README.md](README.md) para documentación completa
- 🚀 Ver [DEPLOYMENT.md](DEPLOYMENT.md) para despliegue
- 🤝 Contribuye en [CONTRIBUTING.md](CONTRIBUTING.md)

## 🚀 Desplegar

```bash
# Render.com (Gratis, SSL automático)
# 1. Push a GitHub
# 2. Conectar repo en Render
# 3. Configurar variables de entorno
# 4. ¡Listo! En vivo en 2 minutos

# Ver más: DEPLOYMENT.md
```

---

**¡Listo para usar!** ✨

Cualquier duda, abre un issue en GitHub.
