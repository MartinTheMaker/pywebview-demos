# pywebview-Demos

Zwei kleine Desktop-Apps zeigen, wie Python mit einer Oberfläche aus HTML, CSS und JavaScript kommuniziert. Beide laufen nach der Installation offline.

| Demo | Ausprobieren | Einstieg in den Code |
| --- | --- | --- |
| **Werkbank** | Rechnen, Textdateien öffnen und speichern, Fenster steuern | [Python und eingebettete Oberfläche](werkbank/main.py) |
| **Spiralgarten** | Eine 3D-Spirale drehen, zoomen und ihren Aufbau verändern | [Python](threejs/main.py) · [HTML](threejs/web/index.html) · [Three.js-Szene](threejs/web/scene.js) |

## Schnellstart unter Windows

Getestet mit Python 3.13 und pywebview 6.2.1. Für den Start aus dem Quellcode wird unter Windows die WebView2-Runtime benötigt. Der Spiralgarten setzt außerdem WebGL 2 voraus.

Im Repo-Ordner in PowerShell eine virtuelle Umgebung einrichten und die Werkbank starten.

~~~powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python werkbank/main.py
~~~

Nach dem Schließen der Werkbank den Spiralgarten starten.

~~~powershell
python threejs/main.py
~~~

Mit gedrückter Maustaste drehen und mit dem Mausrad zoomen. Vergleiche **137,51°** mit **144°**. Bei 144° ergeben fünf Schritte genau zwei volle Umdrehungen. Deshalb liegen die Kugeln auf fünf Strahlen.

## Wie Python und JavaScript zusammenspielen

Beide Demos übergeben beim Erstellen des Fensters ein Python-Objekt als `js_api`. Sobald die Schnittstelle bereit ist, kann JavaScript dessen öffentliche Methoden über `window.pywebview.api` aufrufen.

- In der **Werkbank** ruft das Formular `api.calculate(...)` auf und zeigt das Ergebnis an. Für die Gegenrichtung ruft Python in `send_signal()` über `evaluate_js()` die JavaScript-Funktion `receivePythonSignal()` auf.
- Im **Spiralgarten** berechnet Python in `API.spiral()` die Koordinaten. JavaScript holt sie mit `await window.pywebview.api.spiral(n, angle.valueAsNumber)` und zeichnet die Kugeln mit einem einzigen `InstancedMesh`.

## Spiralgarten als einzelne Windows-EXE

Für den Build auf Windows x64 mit 64-Bit-Python in der aktivierten Umgebung ausführen.

~~~powershell
python -m pip install -r requirements-build.txt
powershell -ExecutionPolicy Bypass -File .\build-threejs.ps1
~~~

Das [Build-Skript](build-threejs.ps1) lädt die WebView2 Fixed Version Runtime 156.0.4314.42 von Microsoft, falls `webview2-x64.cab` fehlt. Eine vorhandene Datei lässt sich auch mit `-CabPath` angeben. Das Skript prüft die SHA-256-Prüfsumme und bündelt die Runtime, Python und die Webdateien mit PyInstaller.

Die Ausgabe **`dist/Spiralgarten-x64.exe`** ist für Windows 10/11 x64 vorgesehen. Beim Start entpackt sie die Dateien temporär. Eine separate Installation von Python oder WebView2 entfällt. Für Runtime-Updates müssen Download-URL und Prüfsumme angepasst und die EXE neu gebaut werden.

## Tests

Die Python-Tests prüfen die Rechenarten, ungültige Eingaben und die Geometrie bei 144°. Der zweite Befehl startet den Spiralgarten in einem unsichtbaren Fenster und schreibt das Ergebnis der Prüfung von Python-Anbindung und WebGL 2 in eine Logdatei.

~~~powershell
python -m unittest discover -s tests
python threejs/main.py --smoke-test "$PWD\smoke.log"
Get-Content .\smoke.log
~~~

## Drittanbieter

[Three.js 0.169.0](https://cdn.jsdelivr.net/npm/three@0.169.0/build/three.module.min.js) liegt mit seiner [MIT-Lizenz](threejs/web/three.LICENSE.txt) im Repo. Für die eingebettete WebView2-Runtime siehe [Microsofts Hinweise zur Verteilung](https://learn.microsoft.com/microsoft-edge/webview2/concepts/distribution#the-fixed-version-runtime-distribution-mode).

## Lizenz

Die beiden Demos und das Build-Skript stehen unter der [MIT-Lizenz](LICENSE). Die Lizenzhinweise der jeweiligen Drittanbieter bleiben bestehen.
