# OrbitWatch Desktop — Suivi des satellites sous Windows

**Langues :** [Português](../README.md) · [English](README.en.md) · [Español](README.es.md) · Français · [Русский](README.ru.md)

**Powered by Pantheon Team @ 2026** · Code source sous licence MIT

OrbitWatch Desktop est une application de bureau **autonome pour Windows x64**, open source et utilisable hors ligne. Elle présente un globe terrestre 3D interactif et calcule des positions orbitales prévues par **SGP4/SDP4 (satellite.js)** à partir de données CelesTrak ou de TLE importés. **Il s'agit de prévisions, pas de télémétrie en direct ni d'un outil de sécurité des vols spatiaux.**

## Fonctionnalités

- Globe WebGL, positions de plusieurs satellites, orbite de l'objet sélectionné et trace au sol (*ground track*).
- Recherche par nom, identifiant NORAD, groupe/catégorie et opérateur **déduit par heuristique**.
- Détails : latitude/longitude, altitude WGS84, vitesse inertielle, inclinaison, période approximative et âge des éléments orbitaux.
- Coordonnées manuelles de l'observateur : passages prévus sur 48 h au-dessus de 10° d'élévation, azimut, élévation et distance instantanés.
- Horloge en temps réel, simulation ±24 h, thèmes clair/sombre, affichage simultané de plusieurs satellites.
- Téléchargements optionnels CelesTrak **CSV/OMM** (identifiants NORAD à plus de cinq chiffres), groupes Stations, GPS, Starlink, etc. ; import de TLE 2LE/3LE avec vérification de somme de contrôle.
- Cache local, exemple historique de l'ISS et **orbites de démonstration synthétiques explicitement signalées**.
- Mention obligatoire dans la fenêtre et le dialogue d'import : **Powered by Pantheon Team @ 2026**.

## Installation

Pour exécuter l'application : **Windows 10/11 x64** et pilotes graphiques compatibles WebGL. Téléchargez `OrbitWatchDesktop.exe` depuis les **Releases** d'un dépôt dont la compilation a réussi, puis lancez-le. Aucun serveur ni compte n'est nécessaire. La connexion Internet est facultative pour la démo, mais requise pour actualiser les éléments. Le fichier autonome contient Python, QtWebEngine, JavaScript et la texture terrestre ; PyInstaller extrait temporairement ses composants au démarrage. Le fichier peut être volumineux et un EXE non signé peut déclencher une alerte Windows.

## Compiler l'exécutable Windows

Installez **Python 3.12 x64** avec pip, **Node.js 22 et npm**, ainsi que PowerShell. À la racine du projet :

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\build.ps1
```

Après l'installation des dépendances, les vérifications et les tests, vous trouverez `dist\OrbitWatchDesktop.exe`. Compilation manuelle :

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

Il faut compiler sous Windows pour obtenir le `.exe`. En développement, après compilation du frontend : `.\.venv\Scripts\python.exe -m native.app`.

## Exemples d'utilisation

Ouvrez l'application, choisissez un groupe CelesTrak, cliquez sur **Mettre à jour**, puis sélectionnez un satellite pour afficher son orbite et sa trace au sol. Saisissez des coordonnées d'observation, par exemple Paris `48.8566, 2.3522` ou Rio `-22.9068, -43.1729`, et validez pour calculer les passages. Utilisez le curseur pour explorer ±24 heures. Pour importer un TLE, ouvrez **Importar TLE** (interface actuellement en portugais), collez un ensemble 2/3 lignes ou choisissez un fichier `.tle`/`.txt` valide.

## Configuration et cache local

`catalog.json` et `settings.json` sont enregistrés dans le répertoire AppData de l'utilisateur (généralement `%APPDATA%\Pantheon Team\OrbitWatch Desktop\`), ou dans le dossier indiqué par `ORBITWATCH_DATA_DIR`. Les données déjà récupérées restent accessibles hors ligne. L'application vérifie les groupes Stations/GPS et le dernier groupe choisi, sans interroger le même groupe CelesTrak à moins de **deux heures d'intervalle** (valeur par défaut : 3 h), même en cas d'erreur ou de demande manuelle. Modifier l'actualisation automatique dans `settings.json` lorsque l'application est fermée. Les coordonnées de l'observateur ne sont pas transmises à CelesTrak.

## GitHub et Releases

Créez un dépôt public, envoyez les fichiers et conservez `LICENSE`. GitHub Actions teste et crée l'exécutable Windows en artefact ; une étiquette versionnée déclenche un **Release** contenant le binaire :

```powershell
git init
git add .
git commit -m "OrbitWatch Desktop initial"
git branch -M main
git remote add origin https://github.com/VOTRE-COMPTE/orbitwatch-desktop.git
git push -u origin main
git tag v1.0.0
git push origin v1.0.0
```

Le ZIP source n'inclut **pas** de `.exe` compilé. Vérifiez la réussite de la CI avant diffusion.

## Contribution, tests et limites

Consultez [CONTRIBUTING.md](../CONTRIBUTING.md), [SECURITY.md](../SECURITY.md) et [ARCHITECTURE.md](ARCHITECTURE.md). Exécutez `python -m pytest -q` et `npm run check` dans `frontend/`. Proposez des pull requests documentées avec tests. La précision dépend de la fraîcheur des données ; l'altitude est comprimée visuellement et les prévisions de passages proviennent d'un échantillonnage numérique approximatif. Respectez les [règles de CelesTrak](https://celestrak.org/usage-policy.php) : leurs données ne sont pas automatiquement sous licence MIT.

## Licence et crédits

Code source **MIT**. Qt/PySide6, les bibliothèques tierces et les images disposent de licences distinctes. Voir [ATTRIBUTION.md](../ATTRIBUTION.md). Texture terrestre NASA Blue Marble ; données orbitales CelesTrak. Aucune approbation de ces organismes n'est revendiquée.

**Powered by Pantheon Team @ 2026**
