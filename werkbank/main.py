"""Interaktive Desktop-Demo. Start mit python main.py (pywebview ab 6.0)."""

import json
import math
import operator
import platform
from datetime import datetime
from importlib.metadata import version
from pathlib import Path

import webview


MAX_NOTE_BYTES = 256 * 1024
TEXT_FILES = ("Textdateien (*.txt)",)
OPERATIONS = {
    "add": operator.add,
    "subtract": operator.sub,
    "multiply": operator.mul,
    "divide": operator.truediv,
}


class API:
    """Die öffentlichen Methoden bilden die JavaScript-Schnittstelle."""

    def __init__(self):
        self._window = None

    def runtime_info(self):
        return {
            "python": platform.python_version(),
            "pywebview": version("pywebview"),
            "system": platform.system(),
        }

    def calculate(self, a, b, operation="multiply"):
        if operation not in OPERATIONS:
            raise ValueError("Unbekannte Rechenart.")

        try:
            left, right = float(a), float(b)
        except (TypeError, ValueError, OverflowError):
            raise ValueError("Bitte zwei gültige Zahlen eingeben.") from None
        if not (math.isfinite(left) and math.isfinite(right)):
            raise ValueError("Bitte zwei endliche Zahlen eingeben.")

        try:
            result = OPERATIONS[operation](left, right)
        except ZeroDivisionError:
            raise ValueError("Division durch null ist nicht möglich.") from None
        if not math.isfinite(result):
            raise ValueError("Das Ergebnis liegt außerhalb des Zahlenbereichs.")
        return result

    def send_signal(self):
        # JSON hält die Nutzdaten als JavaScript-Argument korrekt maskiert.
        timestamp = datetime.now().astimezone().isoformat(timespec="seconds")
        return self._window.evaluate_js(f"receivePythonSignal({json.dumps(timestamp)})")

    def open_note(self):
        selection = self._window.create_file_dialog(webview.FileDialog.OPEN, file_types=TEXT_FILES)
        if not selection:
            return None

        path = Path(selection[0])
        try:
            with path.open("rb") as note:
                data = note.read(MAX_NOTE_BYTES + 1)
            if len(data) > MAX_NOTE_BYTES:
                raise ValueError("Textdateien dürfen höchstens 256 KiB groß sein.")
            content = data.decode("utf-8-sig")
        except UnicodeDecodeError:
            raise ValueError("Die Datei muss als UTF-8 gespeichert sein.") from None
        except OSError as error:
            raise ValueError(f"Die Datei konnte nicht geöffnet werden. {error.strerror}") from None
        return {"name": path.name, "content": content}

    def save_note(self, content):
        data = content.encode("utf-8")
        if len(data) > MAX_NOTE_BYTES:
            raise ValueError("Der Text darf höchstens 256 KiB groß sein.")

        selection = self._window.create_file_dialog(
            webview.FileDialog.SAVE,
            save_filename="notiz.txt",
            file_types=TEXT_FILES,
        )
        if not selection:
            return None

        path = Path(selection[0])
        try:
            path.write_bytes(data)
        except OSError as error:
            raise ValueError(f"Die Datei konnte nicht gespeichert werden. {error.strerror}") from None
        return path.name

    def confirm_clear_note(self):
        return self._window.create_confirmation_dialog(
            "Editor leeren", "Soll der aktuelle Text aus dem Editor entfernt werden?"
        )

    def confirm_replace_note(self):
        return self._window.create_confirmation_dialog(
            "Ungespeicherte Änderungen", "Soll die geöffnete Datei den Text im Editor ersetzen?"
        )

    def maximize(self):
        self._window.maximize()

    def restore(self):
        self._window.restore()

    def minimize(self):
        self._window.minimize()

    def open_info_window(self):
        webview.create_window("Über die Demo", html=INFO_HTML, width=450, height=300)


INFO_HTML = """<!doctype html>
<html lang="de">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Über die Demo</title>
    <style>
        body { margin: 0; padding: 32px; font: 16px/1.6 system-ui, sans-serif;
               background: #f7f5ef; color: #222b28; }
        h1 { margin: 0; font: 36px Georgia, serif; }
        code { color: #a63e26; }
    </style>
</head>
<body>
    <h1>Ein zweites Fenster</h1>
    <p>Dieses Fenster entstand zur Laufzeit über <code>webview.create_window()</code>.
       Es hat eigenes HTML und lässt sich unabhängig vom Hauptfenster schließen.</p>
</body>
</html>
"""


HTML = """<!doctype html>
<html lang="de">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>pywebview Werkbank</title>
    <style>
        :root {
            color-scheme: light;
            --page: #f7f5ef;
            --paper: #fffefa;
            --ink: #222b28;
            --muted: #59635e;
            --line: #dedfd5;
            --accent: #a63e26;
            --green: #214f40;
            font: 15px/1.5 system-ui, sans-serif;
            color: var(--ink);
            background: var(--page);
        }
        * { box-sizing: border-box; }
        body { margin: 0; }
        h1, h2, p { margin: 0; }
        h1, h2 { font-family: Georgia, serif; font-weight: normal; line-height: 1.08; }
        a { color: inherit; }
        button, input, select, textarea { font: inherit; }
        button, input, select, textarea { border: 1px solid var(--line); border-radius: 6px; }
        button { padding: .5rem .85rem; color: var(--ink); background: var(--paper); cursor: pointer; }
        button:hover:enabled { border-color: var(--green); }
        button:disabled { opacity: .55; cursor: default; }
        button.primary { color: white; border-color: var(--green); background: var(--green); }
        button.primary:hover:enabled { background: #173c30; }
        :focus-visible { outline: 2px solid var(--accent); outline-offset: 3px; }
        .shell { max-width: 1280px; margin-inline: auto; padding-inline: clamp(16px, 4vw, 52px); }
        .topbar { border-bottom: 1px solid var(--line); }
        .topbar .shell, .section-heading, .editor-meta {
            display: flex; justify-content: space-between; align-items: center; gap: .75rem;
        }
        .topbar .shell { min-height: 56px; flex-wrap: wrap; padding-block: .6rem; }
        .brand { display: flex; align-items: center; gap: .65rem; font-weight: 700; }
        .brand-mark {
            display: grid; place-items: center; width: 27px; height: 27px; border-radius: 6px;
            background: var(--green); color: white; font: 15px Consolas, monospace;
        }
        .connection { display: inline-flex; align-items: center; gap: .5rem; color: var(--muted); }
        .connection::before {
            content: ""; width: 8px; height: 8px; border-radius: 50%; background: #b66a36;
        }
        .connection.ready::before { background: #398465; }
        main { padding-block: clamp(20px, 3vw, 36px) 36px; }
        .hero {
            display: grid; grid-template-columns: 1fr minmax(290px, .75fr); align-items: center;
            gap: 1.5rem; padding: clamp(22px, 4vw, 44px); border-radius: 12px;
            color: #faf7ee; background-color: #1d3831;
            background-image: radial-gradient(#ffffff1f 1px, transparent 1px);
            background-size: 19px 19px;
        }
        h1 { font-size: clamp(2.4rem, 5vw, 4.5rem); letter-spacing: -.05em; }
        h2 { font-size: 1.7rem; }
        .hero p { color: #d3ded5; max-width: 42ch; margin-top: .75rem; }
        .bridge {
            display: grid; grid-template-columns: 1fr auto 1fr; gap: .6rem;
            align-items: center; margin-bottom: .65rem;
        }
        .endpoint {
            padding: .65rem .5rem; text-align: center; background: #27473d;
            border: 1px solid #6b897c; border-radius: 6px;
        }
        .bridge-arrow { color: #ffd1aa; font-size: 1.5rem; }
        .runtime, .mono { font-family: Consolas, "Courier New", monospace; }
        .runtime { color: #d3ded5; text-align: center; font-size: .82rem; }
        .grid {
            display: grid; grid-template-columns: repeat(2, minmax(0, 1fr));
            align-items: start; gap: 14px; margin-top: 16px;
        }
        .column { display: grid; gap: 14px; min-width: 0; }
        .panel { padding: clamp(16px, 2vw, 24px); background: var(--paper);
                 border: 1px solid var(--line); border-radius: 10px; }
        .panel p { color: var(--muted); margin-block: .4rem .8rem; }
        fieldset { border: 0; padding: 0; margin: 0; min-width: 0; }
        .calculator { display: grid; grid-template-columns: 1fr auto 1fr; gap: .5rem; }
        label { display: grid; gap: .25rem; font-size: .87rem; }
        input, select, textarea {
            min-width: 0; width: 100%; padding: .5rem .6rem; background: #faf9f5; color: var(--ink);
        }
        textarea { display: block; min-height: 134px; resize: vertical; }
        .actions { display: flex; flex-wrap: wrap; align-items: center; gap: .5rem; margin-top: .75rem; }
        .result { margin-left: auto; font-size: 1.2rem; color: var(--green); overflow-wrap: anywhere; }
        .result.error { color: var(--accent); font-size: .93rem; }
        .feedback { display: block; min-height: 1.5em; margin-top: .5rem; font-size: .88rem;
                    color: var(--muted); overflow-wrap: anywhere; }
        .editor-meta { flex-wrap: wrap; margin-top: .4rem; color: var(--muted); font-size: .82rem; }
        #note-file { overflow-wrap: anywhere; }
        #viewport { color: var(--muted); font-size: .85rem; white-space: nowrap; }
        .activity {
            list-style: none; margin: .65rem 0 0; padding: 0;
            max-height: 10.5rem; overflow: auto; font-size: .85rem;
        }
        .activity li { display: grid; grid-template-columns: auto 1fr; gap: .7rem;
                       padding: .35rem 0; border-top: 1px solid var(--line); overflow-wrap: anywhere; }
        .activity time { color: var(--muted); }
        @media (max-width: 740px) {
            .hero, .grid { grid-template-columns: 1fr; }
            .bridge { max-width: 24rem; margin-inline: auto; }
        }
    </style>
</head>
<body>
    <header class="topbar">
        <div class="shell">
            <div class="brand"><span class="brand-mark" aria-hidden="true">&gt;_</span> pywebview</div>
            <div id="connection" class="connection" role="status">Warte auf Python …</div>
        </div>
    </header>
    <main class="shell">
        <section class="hero" aria-labelledby="page-title">
            <div>
                <h1 id="page-title">Desktop-Werkbank</h1>
                <p>Mit JavaScript rechnen, Textdateien bearbeiten und das native Fenster steuern.
                   Python beantwortet Aufrufe und kann selbst JavaScript ausführen.</p>
            </div>
            <div>
                <div class="bridge mono" aria-label="JavaScript und Python sind in beide Richtungen verbunden">
                    <span class="endpoint">JavaScript</span>
                    <span class="bridge-arrow" aria-hidden="true">⇄</span>
                    <span class="endpoint">Python</span>
                </div>
                <div id="runtime" class="runtime"></div>
            </div>
        </section>

        <div class="grid">
            <div class="column">
                <section class="panel" aria-labelledby="calc-title">
                    <h2 id="calc-title">Rechner</h2>
                    <p>Die Eingaben gehen an Python. Das Ergebnis kommt zurück ins Formular.</p>
                    <form id="calc">
                        <fieldset data-bridge disabled>
                            <div class="calculator">
                                <label>Zahl A<input id="number-a" type="number" step="any" value="12" required></label>
                                <label>Rechenart<select id="operation">
                                    <option value="add">+</option>
                                    <option value="subtract">−</option>
                                    <option value="multiply" selected>×</option>
                                    <option value="divide">÷</option>
                                </select></label>
                                <label>Zahl B<input id="number-b" type="number" step="any" value="8" required></label>
                            </div>
                            <div class="actions">
                                <button class="primary" type="submit">Berechnen</button>
                                <output id="result" class="result mono" for="number-a operation number-b"
                                        aria-live="polite">—</output>
                            </div>
                        </fieldset>
                    </form>
                </section>
                <section class="panel" aria-labelledby="window-title">
                    <div class="section-heading">
                        <h2 id="window-title">Fenster</h2>
                        <span id="viewport" class="mono" title="Größe des Webview-Inhalts"></span>
                    </div>
                    <p>Steuere das Hauptfenster oder öffne ein separates Infofenster.</p>
                    <fieldset class="actions" data-bridge disabled>
                        <button id="info-window" type="button">Infofenster öffnen</button>
                        <button id="maximize" type="button">Maximieren</button>
                        <button id="restore" type="button">Wiederherstellen</button>
                        <button id="minimize" type="button">Minimieren</button>
                    </fieldset>
                </section>
            </div>

            <div class="column">
                <section class="panel" aria-labelledby="notes-title">
                    <h2 id="notes-title">Texteditor</h2>
                    <p>Öffne und speichere UTF-8-Text über die nativen Dateidialoge.</p>
                    <fieldset id="editor" data-bridge disabled>
                        <textarea id="note" aria-labelledby="notes-title" spellcheck="false"
                                  placeholder="Hier eine Notiz schreiben …"></textarea>
                        <div class="editor-meta">
                            <span id="note-file">Neue Notiz</span>
                            <span id="note-size" class="mono">0 Zeichen</span>
                        </div>
                        <div class="actions">
                            <button id="open-note" type="button">Öffnen</button>
                            <button id="save-note" class="primary" type="button">Speichern unter</button>
                            <button id="clear-note" type="button">Leeren</button>
                        </div>
                    </fieldset>
                    <output id="note-feedback" class="feedback" aria-live="polite"></output>
                </section>
                <section class="panel" aria-labelledby="activity-title">
                    <div class="section-heading">
                        <h2 id="activity-title">Aktivität</h2>
                        <fieldset data-bridge disabled>
                            <button id="send-signal" type="button">Python-Signal testen</button>
                        </fieldset>
                    </div>
                    <ul id="activity" class="activity" role="log" aria-label="Letzte Aktivitäten"></ul>
                </section>
            </div>
        </div>
    </main>
    <script>
        const byId = id => document.getElementById(id);
        const note = byId("note");
        const noteFile = byId("note-file");
        const activity = byId("activity");
        let savedNote = "";
        let noteName = "Neue Notiz";
        const clock = new Intl.DateTimeFormat("de-DE", {
            hour: "2-digit", minute: "2-digit", second: "2-digit"
        });
        const numbers = new Intl.NumberFormat("de-DE", { maximumSignificantDigits: 15 });

        function log(message) {
            const entry = document.createElement("li");
            const time = document.createElement("time");
            const label = document.createElement("span");
            const now = new Date();
            time.dateTime = now.toISOString();
            time.textContent = clock.format(now);
            label.textContent = message;
            entry.append(time, label);
            activity.append(entry);
            if (activity.children.length > 16) activity.firstElementChild.remove();
            activity.scrollTop = activity.scrollHeight;
        }

        async function run(control, action, reportError = message => log(message)) {
            control.disabled = true;
            try {
                await action(window.pywebview.api);
            } catch (error) {
                reportError(error.message || String(error));
            } finally {
                control.disabled = false;
            }
        }

        function bind(id, action) {
            const button = byId(id);
            button.addEventListener("click", () => run(button, action));
        }

        function receivePythonSignal(timestamp) {
            log("Python → JavaScript · Signal um " + clock.format(new Date(timestamp)));
            return true;
        }

        function refreshViewport() {
            byId("viewport").textContent = window.innerWidth + " × " + window.innerHeight + " px";
        }

        function refreshNoteDetails() {
            const length = Array.from(note.value).length;
            byId("note-size").textContent = numbers.format(length) + " Zeichen";
            noteFile.textContent = noteName + (note.value === savedNote ? "" : " · ungespeichert");
        }

        function noteMessage(message) {
            byId("note-feedback").textContent = message;
            log(message);
        }

        function bindEditor(id, action) {
            byId(id).addEventListener("click", () => run(byId("editor"), action, noteMessage));
        }

        window.addEventListener("pywebviewready", async () => {
            byId("connection").textContent = "Mit Python verbunden";
            byId("connection").classList.add("ready");
            document.querySelectorAll("[data-bridge]").forEach(fieldset => fieldset.disabled = false);
            log("JavaScript-Schnittstelle bereit.");
            try {
                const info = await window.pywebview.api.runtime_info();
                byId("runtime").textContent =
                    "Python " + info.python + " · pywebview " + info.pywebview + " · " + info.system;
            } catch (error) {
                log("Laufzeitdaten konnten nicht gelesen werden.");
            }
        }, { once: true });

        const calculator = byId("calc");
        calculator.addEventListener("submit", event => {
            event.preventDefault();
            const a = byId("number-a").value;
            const b = byId("number-b").value;
            const operation = byId("operation");
            const result = byId("result");
            run(calculator.querySelector("fieldset"), async api => {
                const value = await api.calculate(a, b, operation.value);
                result.value = numbers.format(value);
                result.classList.remove("error");
                log("Python → JavaScript · Ergebnis " + result.value);
            }, message => {
                result.value = message;
                result.classList.add("error");
                log("Rechner · " + message);
            });
        });

        note.addEventListener("input", refreshNoteDetails);
        bindEditor("open-note", async api => {
            if (note.value !== savedNote && !await api.confirm_replace_note()) return;
            const file = await api.open_note();
            if (file) {
                note.value = file.content;
                savedNote = note.value;
                noteName = file.name;
                refreshNoteDetails();
                noteMessage("Geöffnet · " + file.name);
            } else {
                noteMessage("Öffnen abgebrochen.");
            }
        });
        bindEditor("save-note", async api => {
            const filename = await api.save_note(note.value);
            if (filename) {
                savedNote = note.value;
                noteName = filename;
                refreshNoteDetails();
            }
            noteMessage(filename ? "Gespeichert · " + filename : "Speichern abgebrochen.");
        });
        bindEditor("clear-note", async api => {
            if (note.value !== "" || noteName !== "Neue Notiz") {
                if (note.value && !await api.confirm_clear_note()) return;
                note.value = "";
                savedNote = "";
                noteName = "Neue Notiz";
                refreshNoteDetails();
                noteMessage("Editor geleert.");
            }
        });

        bind("info-window", async api => {
            await api.open_info_window();
            log("Infofenster geöffnet.");
        });
        bind("minimize", async api => {
            await api.minimize();
            log("Hauptfenster minimiert.");
        });
        bind("maximize", async api => {
            await api.maximize();
            log("Hauptfenster maximiert.");
        });
        bind("restore", async api => {
            await api.restore();
            log("Hauptfenster wiederhergestellt.");
        });
        bind("send-signal", async api => {
            log("JavaScript → Python · Signal angefordert");
            await api.send_signal();
        });

        window.addEventListener("resize", refreshViewport);
        refreshViewport();
    </script>
</body>
</html>
"""


def main():
    api = API()
    api._window = webview.create_window(
        "pywebview Werkbank",
        html=HTML,
        js_api=api,
        width=1160,
        height=800,
        min_size=(420, 470),
        background_color="#f7f5ef",
        text_select=True,
    )
    webview.start()


if __name__ == "__main__":
    main()
