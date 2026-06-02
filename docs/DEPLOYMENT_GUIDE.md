# 📊 Guía de Deployment - Estadística Aplicada

## **Deploy a Streamlit Cloud (Recomendado - GRATIS)**

### Paso 1: Preparar el repositorio en GitHub
```bash
# Si no está en GitHub aún:
cd c:\Users\Thinkpad\Documents\TEC\PROYECTO\ ESTADISTICA\Estadistica-aplicada-1-main\Estadistica-aplicada-1-main

git init
git add .
git commit -m "Estadística Aplicada - Versión lista para deploy"
git branch -M main
git remote add origin https://github.com/TU_USUARIO/estadistica-aplicada.git
git push -u origin main
```

### Paso 2: Crear cuenta en Streamlit Cloud
1. Ve a https://streamlit.io/cloud
2. Haz click en "Sign up"
3. Usa tu cuenta de GitHub

### Paso 3: Deploy automático
1. En Streamlit Cloud: "New app"
2. Conecta tu repo de GitHub
3. **Repository:** `estadistica-aplicada`
4. **Branch:** `main`
5. **Main file path:** `app_streamlit.py`
6. Click "Deploy"

**¡Listo!** La app estará en: `https://estadistica-aplicada-[random].streamlit.app`

---

## **Alternativa: Deploy a Heroku (Si Streamlit Cloud falla)**

### Paso 1: Crear Procfile
```bash
echo "web: streamlit run app_streamlit.py" > Procfile
```

### Paso 2: Instalar Heroku CLI
- Descarga desde https://devcenter.heroku.com/articles/heroku-cli

### Paso 3: Deploy
```bash
heroku login
heroku create tu-app-nombre
git push heroku main
```

---

## **Archivos necesarios para deployment ✓**

- ✓ `app_streamlit.py` - App principal
- ✓ `requirements.txt` - Dependencias (actualizado)
- ✓ `.streamlit/config.toml` - Configuración Streamlit
- ✓ `.gitignore` - Qué no subir
- ✓ Módulos internos: `aplicacion/`, `cargadores/`, `dominio/`, `visualizacion/`

---

## **Verificación pre-deployment**

```bash
# 1. Sintaxis correcta
python -m py_compile app_streamlit.py

# 2. Corre localmente sin errores
streamlit run app_streamlit.py

# 3. Prueba los 3 modos:
#    - Entrada Manual: Pega "5,6,7,8,9"
#    - Modo Legacy: Carga CSVs
#    - Modo Universal: Carga CSV cualquiera
```

---

## **Resumen de cambios realizados**

### Funcionalidades agregadas:
- ✅ **Entrada Manual (Calculadora):** Input de números con comas → Análisis completo
- ✅ **Modo Legacy:** Análisis específico para datos hoteleros
- ✅ **Modo Universal:** CSV flexible de cualquier fuente
- ✅ **UI Horizontal:** Sin sidebar, layout limpio y profesional
- ✅ **Estadísticas completas:** Media, mediana, moda, desviación, histograma

### Archivos modificados:
- `app_streamlit.py` - Refactorizado con 3 modos separados
- `requirements.txt` - Añadidas pandas y numpy
- `.streamlit/config.toml` - Nuevo (configuración)

---

## **URL Final**
Una vez deployed en Streamlit Cloud:
```
https://estadistica-aplicada-[random].streamlit.app
```

Comparte este link con tu profesor ✓
