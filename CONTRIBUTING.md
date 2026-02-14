# Guía de Contribución

¡Gracias por tu interés en contribuir a StockTracker! Este documento proporciona directrices para contribuir al proyecto.

## 🚀 Cómo Contribuir

### Reportar Bugs

Si encuentras un bug, por favor abre un issue en GitHub con:

1. **Título descriptivo** del problema
2. **Descripción detallada** de qué ocurre
3. **Pasos para reproducir** el problema
4. **Comportamiento esperado** vs. actual
5. **Información del sistema**: OS, versión de Python, navegador
6. **Logs o screenshots** si es relevante

### Solicitar Features

Para sugerir nuevas características:

1. Abre un issue con el label `enhancement`
2. Describe claramente el caso de uso
3. Explica por qué sería útil
4. Sugiere posibles soluciones si tienes ideas

### Enviar Pull Requests

1. **Fork el repositorio**
   ```bash
   git clone https://github.com/tu-usuario/StockTrackerKimi.git
   cd StockTrackerKimi
   ```

2. **Crea una rama feature**
   ```bash
   git checkout -b feature/tu-feature
   # o para bugfixes:
   git checkout -b fix/nombre-del-bug
   ```

3. **Haz tus cambios**
   - Asegúrate de seguir el estilo de código del proyecto
   - Escribe commits descriptivos
   - Comenta código complejo

4. **Prueba tus cambios**
   ```bash
   python app.py
   # Abre http://localhost:5000 y verifica manualmente
   ```

5. **Push a tu fork**
   ```bash
   git push origin feature/tu-feature
   ```

6. **Abre un Pull Request**
   - Describe qué cambios hiciste
   - Referencia any issues relacionados (#123)
   - Incluye screenshots si es UI

## 📝 Estilo de Código

### Python
- Sigue PEP 8
- Usa nombres descriptivos
- Comenta funciones complejas
- Máximo 100 caracteres por línea

Ejemplo:
```python
def fetch_company_data(symbol: str) -> dict:
    """
    Fetch company information from API.
    
    Args:
        symbol: Stock ticker symbol (e.g., 'AAPL')
    
    Returns:
        Dictionary with company data or None if not found
    """
    # Implementation
    pass
```

### JavaScript
- Use camelCase para variables/funciones
- Use PascalCase para clases/componentes
- Usa `const` por defecto, `let` cuando sea necesario
- Comenta lógica compleja

Ejemplo:
```javascript
const fetchCompanyPrices = async (companyId) => {
    try {
        const response = await axios.get(`/api/companies/${companyId}/prices`);
        return response.data;
    } catch (error) {
        console.error('Error fetching prices:', error);
        return null;
    }
};
```

### HTML/CSS
- Usa clases BEM para CSS personalizado
- Usa Tailwind para estilos utility
- Indenta 4 espacios (código Python), 2 espacios (HTML/JS)

## 🧪 Testing

Aunque actualmente no hay tests automatizados, por favor:

1. Prueba manualmente todos los casos de uso afectados
2. Verifica en diferentes navegadores (Chrome, Firefox, Safari)
3. Prueba en modo light y dark
4. Comprueba responsividad en móvil

## 📋 Checklist antes de Enviar PR

- [ ] Mi código sigue el estilo del proyecto
- [ ] He probado manualmente los cambios
- [ ] He añadido comentarios para código complejo
- [ ] La aplicación inicia sin errores
- [ ] No hay warnings en la consola del navegador
- [ ] Los cambios son descriptivos en los commits

## 🔄 Proceso de Review

1. Un mantenedor revisará tu PR
2. Puede pedir cambios o aclaraciones
3. Una vez aprobado, será mergeado a `main`
4. Tu contribución será reconocida

## 📚 Estructura de Código

### Backend (app.py, models.py, services.py)

**Routes**: Organize por recurso (companies, alerts, news)
**Models**: Una clase por entidad
**Services**: Lógica externa (APIs, datos)

### Frontend (index.html, company.html, app.js)

**Vue Components**: Organiza por funcionalidad
**State**: En el setup() de Vue
**Methods**: Agrupadas por funcionalidad
**Computed**: Para propiedades derivadas

## 🚀 Mejoras Prioritarias

Si quieres contribuir y no sabes por dónde empezar, estos son buenos targets:

1. **Tests automatizados** - Ayuda a prevenir bugs
2. **Autenticación de usuarios** - Seguridad
3. **Notificaciones por email** - Mejora alertas
4. **Análisis técnico adicional** - Valor para usuarios
5. **Documentación de API** - Swagger/OpenAPI
6. **Dark mode mejorado** - Refinamiento UI

## 💬 Comunicación

- **Issues**: Para reportes de bugs y feature requests
- **Discussions**: Para preguntas y ideas
- **Pull Requests**: Para cambios de código

Por favor sé respetuoso y constructivo en toda comunicación.

## 📖 Recursos Útiles

- [Flask Documentation](https://flask.palletsprojects.com/)
- [SQLAlchemy ORM](https://docs.sqlalchemy.org/)
- [Vue 3 Guide](https://vuejs.org/guide/)
- [Tailwind CSS](https://tailwindcss.com/)
- [Finnhub API](https://finnhub.io/docs/api)

## ⚖️ Licencia

Al contribuir, aceptas que tus cambios estén bajo la licencia MIT del proyecto.

---

¡Muchas gracias por tu interés en contribuir! 🙌
