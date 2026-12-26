"""Interaktive Phyllotaxis mit Python und Three.js."""

from math import cos, pi, sin, sqrt
from pathlib import Path
import os
import subprocess
import sys
import time

import webview


class API:
    def spiral(self, count, angle):
        """Verteile die Kugeln von innen nach außen auf einer gewölbten Scheibe."""
        if type(count) is not int or not 50 <= count <= 1500:
            raise ValueError("Erwartet werden 50 bis 1500 Kugeln.")
        if not 120 <= angle <= 150:
            raise ValueError("Der Winkel muss zwischen 120 und 150 Grad liegen.")
        step = angle * pi / 180
        points = []
        for i in range(count):
            r = sqrt(i / count)
            points.append([r * cos(i * step), r * sin(i * step), 0.48 * (0.5 - r*r)])
        return points


def main():
    app_dir = Path(__file__).resolve().parent
    runtime = app_dir / "webview2"
    if getattr(sys, "frozen", False):
        if not (runtime / "msedgewebview2.exe").is_file():
            raise RuntimeError("Die eingebettete WebView2-Runtime fehlt.")
        system = Path(os.environ["SystemRoot"]) / "System32"
        subprocess.run(
            [str(system / "icacls.exe"), str(runtime), "/grant",
             "*S-1-15-2-1:(OI)(CI)(RX)", "*S-1-15-2-2:(OI)(CI)(RX)"],
            check=True, capture_output=True, creationflags=subprocess.CREATE_NO_WINDOW,
        )
        os.environ["WEBVIEW2_BROWSER_EXECUTABLE_FOLDER"] = str(runtime)
        webview.settings["WEBVIEW2_RUNTIME_PATH"] = str(runtime)

    smoke_report = Path(sys.argv[2]) if len(sys.argv) == 3 and sys.argv[1] == "--smoke-test" else None
    page = app_dir / "web" / "index.html"
    window = webview.create_window(
        "Spiralgarten · Three.js", str(page), js_api=API(),
        width=1100, height=760, min_size=(420, 540), background_color="#09191c",
        hidden=smoke_report is not None,
    )

    def smoke_test():
        try:
            for attempt in range(60):
                time.sleep(0.25)
                if window.evaluate_js("""
                    document.querySelector('#status')?.textContent.includes('Ziehen')
                    && !!document.querySelector('canvas').getContext('webgl2')
                """):
                    smoke_report.write_text("OK: Python bridge and WebGL 2", encoding="utf-8")
                    return
            smoke_report.write_text("ERROR: Scene did not initialize", encoding="utf-8")
        finally:
            window.destroy()

    webview.start(smoke_test if smoke_report else None, gui="edgechromium" if sys.platform == "win32" else None)


if __name__ == "__main__":
    main()
