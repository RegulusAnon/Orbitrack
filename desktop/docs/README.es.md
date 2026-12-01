# OrbitWatch Desktop — Seguimiento orbital para Windows

**Idiomas:** [Português](../README.md) · [English](README.en.md) · Español · [Français](README.fr.md) · [Русский](README.ru.md)

**Powered by Pantheon Team @ 2026** · Código fuente MIT

OrbitWatch Desktop es una aplicación **autónoma para Windows x64**, de código abierto y orientada al uso sin conexión. Muestra satélites alrededor de un globo 3D y calcula posiciones previstas con **SGP4/SDP4 (satellite.js)**. Usa elementos orbitales del CelesTrak o TLE importados. **No es telemetría directa ni un sistema apto para decisiones críticas de seguridad espacial.**

## Funciones

- Globo terrestre WebGL, muchos satélites visibles, órbita seleccionada y trayectoria sobre el suelo (*ground track*).
- Búsqueda por nombre, identificador NORAD, grupo/categoría y operador **inferido**.
- Datos detallados: latitud, longitud, altitud WGS84, velocidad inercial, inclinación, período aproximado y antigüedad de los elementos.
- Observador configurado por latitud/longitud; predicción aproximada de pasos en 48 horas por encima de 10° de elevación, azimut y distancia actuales.
- Tiempo real y simulación de ±24 horas; modo claro/oscuro; varios satélites simultáneos.
- Actualización opcional por CelesTrak en **CSV/OMM** (admite IDs NORAD de más de cinco cifras), con grupos de estaciones, GPS, Starlink y otros; importación de archivos `.tle` y `.txt` (2LE/3LE).
- Caché local persistente, ejemplo histórico de la ISS y **órbitas sintéticas identificadas claramente como simulación**.
- Pie de página permanente: **Powered by Pantheon Team @ 2026**.

## Instalar o ejecutar

Requisitos de ejecución: **Windows 10/11 x64**, controlador gráfico con WebGL. Desde la página **Releases** de un repositorio compilado, descarga `OrbitWatchDesktop.exe` y ejecútalo; normalmente no requiere permisos de administrador. El archivo contiene Python, QtWebEngine, la interfaz 3D y texturas. No necesita un servidor ni conexión para abrir el modo demostración. Para actualizar elementos orbitales sí necesita Internet. El formato PyInstaller `--onefile` extrae archivos temporales y el ejecutable puede ser grande debido a QtWebEngine.

## Compilar el `.exe`

Instala **Python 3.12 de 64 bits**, **Node.js 22 + npm**, PowerShell y, opcionalmente, Git. En la carpeta raíz del proyecto:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\build.ps1
```

Se generará `dist\OrbitWatchDesktop.exe` tras instalar las dependencias, compilar el frontend y ejecutar las pruebas. Compilación manual:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-build.txt
cd frontend
npm install
npm run check
npm run build
cd ..
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m PyInstaller --noconfirm --clean --windowed --onefile --name OrbitWatchDesktop --icon assets/orbitwatch.ico --paths . --add-data "ui-dist;ui-dist" --add-data "assets;assets" native/app.py
```

La compilación para Windows debe realizarse en Windows. Para desarrollo, después de compilar la interfaz: `.\.venv\Scripts\python.exe -m native.app`.

## Cómo usarlo

Abre la aplicación, escoge un grupo en **CelesTrak**, pulsa **Actualizar** y selecciona un satélite en el catálogo o el globo. Puedes introducir coordenadas, por ejemplo Madrid `40.4168, -3.7038`, o Río de Janeiro `-22.9068, -43.1729`, y pulsar **Aplicar ubicación** para ver los próximos pasos. Utiliza el control de tiempo para avanzar o retroceder 24 horas. Para importar un elemento TLE, abre **Importar TLE**, pega dos o tres líneas correctas o carga un archivo local; el sistema valida el checksum.

## Caché y configuración

Los archivos `catalog.json` y `settings.json` se almacenan en el directorio AppData del usuario, normalmente `%APPDATA%\Pantheon Team\OrbitWatch Desktop\`; `ORBITWATCH_DATA_DIR` permite elegir otra ruta. Los datos siguen disponibles sin conexión. La actualización por defecto consulta las estaciones/GPS y el último grupo elegido respetando un intervalo mínimo de **dos horas entre peticiones al mismo grupo** (predeterminado: 3 h). Los fallos conservan la caché. Puedes modificar el período y la actualización automática en `settings.json` con la aplicación cerrada. Las coordenadas del usuario **no se envían al CelesTrak**.

## GitHub, compilación automática y publicaciones

Crea un repositorio público, sube esta carpeta y conserva la licencia MIT. GitHub Actions genera el EXE en Windows después de los commits y lo adjunta a **Releases** al publicar una etiqueta:

```powershell
git init
git add .
git commit -m "OrbitWatch Desktop inicial"
git branch -M main
git remote add origin https://github.com/TU-USUARIO/orbitwatch-desktop.git
git push -u origin main
git tag v1.0.0
git push origin v1.0.0
```

El ZIP del código fuente **no incluye por sí mismo un EXE compilado**; comprueba el éxito del workflow y considera la firma digital.

## Contribuciones, pruebas y limitaciones

Consulta [CONTRIBUTING.md](../CONTRIBUTING.md), [SECURITY.md](../SECURITY.md) y [ARCHITECTURE.md](ARCHITECTURE.md). Ejecuta `python -m pytest -q` y `npm run check` dentro de `frontend/`. Propón cambios mediante pull requests con pruebas. Los cálculos son aproximados; la trayectoria puede contener discontinuidades visuales cerca del meridiano ±180° y la escala radial de altitud está comprimida. Respeta la [política de uso de CelesTrak](https://celestrak.org/usage-policy.php); sus datos no se relicencian automáticamente bajo MIT.

## Licencias y créditos

El código fuente utiliza **MIT**. Qt/PySide6, las bibliotecas, los datos e imágenes tienen sus propias licencias. Lee [ATTRIBUTION.md](../ATTRIBUTION.md). Textura: NASA Blue Marble; datos orbitales: CelesTrak. No existe respaldo institucional de esas organizaciones.

**Powered by Pantheon Team @ 2026**
