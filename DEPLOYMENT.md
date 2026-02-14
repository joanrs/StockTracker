# Guía de Despliegue

Este documento proporciona instrucciones para desplegar StockTracker en diferentes plataformas.

## 📦 Requisitos Generales

- Python 3.8+
- pip o conda
- Dominio (opcional)
- Variables de entorno configuradas

## 🚀 Despliegue Local

### Desarrollo
```bash
# 1. Clonar y configurar
git clone https://github.com/tu-usuario/StockTrackerKimi.git
cd StockTrackerKimi
python -m venv venv
source venv/bin/activate

# 2. Instalar dependencias
pip install -r requirements.txt

# 3. Generar datos de prueba
python seed_prices.py

# 4. Ejecutar
python app.py
```

Acceder a `http://localhost:5000`

### Producción Local con Gunicorn
```bash
# Instalar Gunicorn
pip install gunicorn

# Ejecutar (4 workers, puerto 8000)
gunicorn -w 4 -b 0.0.0.0:8000 app:app

# Con Nginx en reverse proxy:
# Configurar Nginx para escuchar puerto 80
# y redirigir a http://localhost:8000
```

## ☁️ Despliegue en Render.com (Recomendado - Gratis)

Render ofrece hosting gratuito con SSL automático.

### Pasos

1. **Preparar el repositorio**
   ```bash
   # Asegurar que exista requirements.txt
   pip freeze > requirements.txt
   
   # Crear Procfile
   echo "web: gunicorn app:app" > Procfile
   ```

2. **Crear cuenta en Render.com**
   - Ir a https://render.com
   - Sign up con GitHub

3. **Conectar repositorio**
   - Click "New +" → "Web Service"
   - Seleccionar repositorio
   - Configurar:
     - **Name**: stocktracker
     - **Environment**: Python 3
     - **Build Command**: `pip install -r requirements.txt`
     - **Start Command**: `gunicorn app:app`
     - **Plan**: Free

4. **Configurar variables de entorno**
   - En Dashboard → Environment
   - Añadir:
     ```
     FINNHUB_API_KEY=tu_clave
     SECRET_KEY=clave_aleatoria_fuerte
     FLASK_ENV=production
     ```

5. **Deploy automático**
   - Renderizará automáticamente en cada push a main

### URL Resultante
`https://stocktracker.onrender.com`

---

## 🚀 Despliegue en Heroku

Heroku requiere plan de pago (no hay opción gratuita desde 2022).

### Pasos

1. **Instalar Heroku CLI**
   ```bash
   # macOS
   brew tap heroku/brew && brew install heroku
   
   # Linux
   curl https://cli-assets.heroku.com/install.sh | sh
   ```

2. **Crear aplicación**
   ```bash
   heroku login
   heroku create stocktracker-tu-usuario
   ```

3. **Configurar variables**
   ```bash
   heroku config:set FINNHUB_API_KEY="tu_clave"
   heroku config:set SECRET_KEY="clave_fuerte"
   heroku config:set FLASK_ENV="production"
   ```

4. **Deploy**
   ```bash
   git push heroku main
   ```

5. **Ver logs**
   ```bash
   heroku logs --tail
   ```

---

## 🐳 Despliegue con Docker

### Dockerfile

```dockerfile
FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV FLASK_APP=app.py
ENV FLASK_ENV=production

EXPOSE 5000

CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "app:app"]
```

### docker-compose.yml

```yaml
version: '3.8'

services:
  web:
    build: .
    ports:
      - "5000:5000"
    environment:
      FINNHUB_API_KEY: ${FINNHUB_API_KEY}
      SECRET_KEY: ${SECRET_KEY}
      FLASK_ENV: production
    volumes:
      - ./instance:/app/instance

  db:
    image: postgres:14
    environment:
      POSTGRES_DB: stocktracker
      POSTGRES_USER: admin
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data

volumes:
  postgres_data:
```

### Ejecutar
```bash
docker-compose up -d
```

---

## 🔒 Configuración de Seguridad

### Variables de Entorno
```bash
# .env en producción
FLASK_ENV=production
SECRET_KEY=cambiar-esto-con-valor-fuerte
FINNHUB_API_KEY=tu_clave_api
```

### SSL/HTTPS
- Render.com: Automático
- Heroku: Incluido
- Servidor propio:
  ```bash
  # Con Let's Encrypt (Certbot)
  sudo certbot certonly --standalone -d tu-dominio.com
  ```

### CORS
Para producción, configurar CORS específicamente:
```python
# En app.py
CORS(app, resources={
    r"/api/*": {
        "origins": ["https://tu-dominio.com"],
        "methods": ["GET", "POST", "PUT", "DELETE"],
        "allow_headers": ["Content-Type"]
    }
})
```

### Base de Datos
- **Desarrollo**: SQLite (OK)
- **Producción**: PostgreSQL o MySQL

Cambiar en app.py:
```python
# PostgreSQL
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv(
    'DATABASE_URL',
    'postgresql://user:password@localhost/stocktracker'
)
```

---

## 📊 Base de Datos en Producción

### PostgreSQL en Render.com

1. Crear PostgreSQL database
   - Dashboard → New → PostgreSQL
   - Copiar connection string

2. Actualizar variable de entorno
   ```
   DATABASE_URL=postgresql://user:password@host/db
   ```

3. Inicializar BD
   ```bash
   python
   >>> from app import app, db
   >>> with app.app_context():
   ...     db.create_all()
   ```

---

## ⚙️ Configuración de Nginx (Servidor propio)

```nginx
server {
    listen 80;
    server_name tu-dominio.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /static/ {
        alias /path/to/app/static/;
    }
}
```

Habilitar:
```bash
sudo ln -s /etc/nginx/sites-available/stocktracker \
    /etc/nginx/sites-enabled/
sudo systemctl reload nginx
```

---

## 📈 Monitoring y Logs

### Render.com
- Dashboard → Logs
- Logs en tiempo real disponibles

### Heroku
```bash
heroku logs --tail          # Logs en vivo
heroku logs -n 50           # Últimas 50 líneas
heroku logs --source app    # Solo de la app
```

### Servidor propio con systemd
```bash
[Unit]
Description=StockTracker
After=network.target

[Service]
User=www-data
WorkingDirectory=/path/to/app
ExecStart=/path/to/app/venv/bin/gunicorn -w 4 app:app

[Install]
WantedBy=multi-user.target
```

Comandos:
```bash
sudo systemctl start stocktracker
sudo systemctl status stocktracker
sudo journalctl -u stocktracker -f  # Logs
```

---

## 🚨 Troubleshooting

### Error: ModuleNotFoundError
```bash
# En Render/Heroku, asegurar:
# 1. requirements.txt está actualizado
pip freeze > requirements.txt
# 2. Push y redeploy
git add requirements.txt
git commit -m "Update dependencies"
git push
```

### Base de datos no se migra
```bash
# SSH a servidor
heroku run python -c "from app import app, db; db.create_all()" -a app-name
# o
render run python -c "from app import app, db; db.create_all()"
```

### Variables de entorno no se cargan
```bash
# Verificar
heroku config          # Heroku
render env list        # Render

# Redeploy fuerza la lectura
git commit --allow-empty -m "Redeploy"
git push
```

---

## ✅ Checklist Pre-Despliegue

- [ ] `requirements.txt` actualizado
- [ ] `.env` no está en git (verificar `.gitignore`)
- [ ] Todas las variables de entorno configuradas
- [ ] Base de datos configurada (si no SQLite)
- [ ] API keys válidas
- [ ] CORS configurado correctamente
- [ ] SECRET_KEY cambiado de valor por defecto
- [ ] FLASK_ENV=production
- [ ] Tests ejecutados localmente
- [ ] README actualizado

---

## 📞 Soporte

Para problemas en el despliegue:
1. Revisar logs
2. Verificar variables de entorno
3. Comprobar permisos de archivos
4. Crear issue en GitHub con detalles

