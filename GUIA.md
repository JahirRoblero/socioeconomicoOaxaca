# Puesta en marcha (Windows PowerShell)

El ETL existente no se modifica. Esta aplicación consulta las tablas del modelo estrella de Neon y la colección municipios de MongoDB Atlas. No hay login ni operaciones de escritura.

1. En backend, copia .env.example como .env. Usa las URL reales de Neon y Atlas que ya probaste, no la URL local de PostgreSQL del ejemplo antiguo. No subas .env al repositorio.
2. Terminal 1, desde la raíz:
   ```powershell
   cd backend
   python -m pip install -r requirements.txt
   python -m uvicorn main:app --reload --port 8000
   ```
3. Terminal 2, desde la raíz:
   ```powershell
   cd frontend
   npm install
   npm run dev
   ```
4. Abre http://localhost:5173. Swagger: http://127.0.0.1:8000/docs.
5. Prueba GET /api/indicadores y GET /api/documentos. Deben devolver los registros municipales y los 15 documentos respectivamente. Verifica que el selector de municipios y las categorías funcionen.

## Metodología
Los KPI del panorama provienen del censo2020 de MongoDB. Las tasas se calculan como suma del numerador / suma del denominador, por 100. Si faltan datos de algún municipio seleccionado, no se muestra una cifra agregada engañosa. Las comparaciones provienen del modelo estrella, separando fuente y referencia temporal. El registro estatal se excluye de las comparaciones municipales. Los establecimientos se suman por sector solamente dentro de la referencia seleccionada.

## Alcance
No se incluyen geometrías municipales porque no están disponibles en el repositorio. El ranking territorial permite comparar sin inventar límites geográficos. Se usa Vite proxy durante el desarrollo. Para desplegar, configurar un proxy inverso que dirija /api al backend.
