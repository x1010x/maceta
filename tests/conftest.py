"""Configuración común para los tests: añade el root del proyecto al sys.path
para poder `import maceta` sin instalarlo, factoriza fixtures de WAVs y
—lo más importante— aísla cada test de los ficheros reales del usuario.

Ningún test debe tocar ~/.maceta_config.json, ~/.maceta_index.json ni las
carpetas downloads/ y archivo/ del repo: la fixture `maceta_aislada` es
autouse y redirige todas esas rutas a un tmp_path.
"""

import os
import sys
from pathlib import Path

import numpy as np
import pytest
import soundfile as sf

# Antes de que nadie importe maceta: el logger se arma al importar y
# escribiría en ~/.maceta.log cada vez que corren los tests.
os.environ.setdefault("MACETA_LOG", "CRITICAL")

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


@pytest.fixture
def sr():
    return 44100


@pytest.fixture
def make_wav(tmp_path, sr):
    """Devuelve una función que crea un WAV en tmp_path.

    Uso:
        p = make_wav("song.wav", seconds=3, freq=440)
    """
    def _make(name, seconds=3.0, freq=440.0, amp=0.3, low_pass_hz=None):
        t = np.arange(int(sr * seconds)) / sr
        y = amp * np.sin(2 * np.pi * freq * t).astype(np.float32)
        # ruido de banda ancha para que haya contenido hasta Nyquist
        y = y + 0.05 * np.random.randn(len(t)).astype(np.float32)
        if low_pass_hz is not None:
            # Filtro pasa-bajos por FFT (simula un fake recodificado)
            spec = np.fft.rfft(y)
            freqs = np.fft.rfftfreq(len(y), 1 / sr)
            spec[freqs > low_pass_hz] = 0
            y = np.fft.irfft(spec, n=len(y)).astype(np.float32)
        p = tmp_path / name
        sf.write(p, y, sr)
        return p
    return _make


# ---------- Aislamiento ----------

#: Rutas globales de maceta.py que apuntan a ~ o al repo.
_RUTAS_AISLADAS = {
    "CONFIG_PATH":   ".maceta_config.json",
    "AUDIT_PATH":    ".maceta-audit.jsonl",
    "REJECTS_PATH":  ".maceta-descartes.json",
    "INDEX_PATH":    ".maceta_index.json",
    "WISHLIST_PATH": ".maceta_wishlist.json",
    "QUEUE_PATH":    ".maceta_queue.json",
    "REPORTS_PATH":  "reportes.txt",
    "SHOT_TMP":      "captura-tmp.png",
    "DOWNLOADS_DIR": "downloads",
    "ARCHIVE_DIR":   "archivo",
    "MACETA_TRASH":  "papelera",
    # Ojo: se calcula al importar a partir de DOWNLOADS_DIR, así que hay
    # que moverlo aparte o los tests escriben en el repo de verdad (y
    # peor: se aprovechan del fichero que dejó la ejecución anterior).
    "DOWNLOAD_LINKS_PATH": "downloads/.maceta_links.json",
}


#: Respuestas por defecto de los diálogos nativos. Un test que necesite
#: otra cosa hace monkeypatch de la suya.
_RESPUESTAS_MODALES = {
    "showinfo": None, "showwarning": None, "showerror": None,
    "askyesno": False, "askokcancel": False, "askretrycancel": False,
    "askquestion": "no", "askyesnocancel": False,
}


@pytest.fixture(autouse=True)
def sin_ventanas_bloqueantes(monkeypatch):
    """Nada de esperar a que una persona haga clic.

    Un messagebox o un selector de ficheros dejan la suite colgada para
    siempre (y obligan al que la corre a aceptar ventanas a mano), así
    que se sustituyen por respuestas fijas.
    """
    import maceta

    for nombre, respuesta in _RESPUESTAS_MODALES.items():
        if hasattr(maceta.messagebox, nombre):
            monkeypatch.setattr(maceta.messagebox, nombre,
                                lambda *a, _r=respuesta, **k: _r)
    for nombre in ("askdirectory", "askopenfilename", "asksaveasfilename"):
        if hasattr(maceta.filedialog, nombre):
            monkeypatch.setattr(maceta.filedialog, nombre,
                                lambda *a, **k: "")
    if hasattr(maceta.filedialog, "askopenfilenames"):
        monkeypatch.setattr(maceta.filedialog, "askopenfilenames",
                            lambda *a, **k: ())


@pytest.fixture(autouse=True)
def maceta_aislada(tmp_path, monkeypatch):
    """Redirige a tmp_path todo lo que maceta escribe fuera del proceso."""
    import maceta

    home = tmp_path / "home"
    home.mkdir(exist_ok=True)
    for attr, nombre in _RUTAS_AISLADAS.items():
        if hasattr(maceta, attr):
            monkeypatch.setattr(maceta, attr, home / nombre)
    # El índice es un singleton en memoria: sin resetearlo, un test
    # arrastra las entradas del anterior.
    monkeypatch.setattr(maceta, "_index_cache", {}, raising=False)
    monkeypatch.setattr(maceta, "_index_dirty", False, raising=False)
    monkeypatch.setattr(maceta, "_rejects_cache", None, raising=False)
    return home


# ---------- Tests que no se ven ----------

def _esconder(win):
    """Deja una ventana mapeada pero invisible.

    En macOS no hay Tk headless (Aqua no habla con Xvfb), así que la
    alternativa a que te salten ventanas por la pantalla mientras
    trabajas es dejarlas transparentes y fuera de foco: el gestor de
    geometría sigue funcionando —los tests miden anchos y divisores— pero
    no se ve nada.
    """
    import tkinter as tk

    try:
        win.attributes("-alpha", 0.0)
    except tk.TclError:
        pass
    try:
        win.geometry("+6000+6000")
    except tk.TclError:
        pass


def _invisibles(monkeypatch):
    """Toda ventana que se abra durante los tests nace invisible y sin
    robar el foco."""
    import tkinter as tk

    original = tk.Toplevel.__init__

    def init(self, *args, **kwargs):
        original(self, *args, **kwargs)
        _esconder(self)

    monkeypatch.setattr(tk.Toplevel, "__init__", init)
    for nombre in ("focus_force", "focus_set", "lift"):
        monkeypatch.setattr(tk.Misc, nombre, lambda self, *a, **k: None)


# ---------- App de Tk para los tests de UI ----------

def _sin_poller(self):
    """Reemplaza _start_activity_poller: deja los dicts que espera el
    resto del código, pero sin timers ni llamadas a slskd."""
    self._activity_search_iids = {}
    self._activity_dl_iids = {}
    self._activity_search_vals = {}
    self._activity_dl_vals = {}


@pytest.fixture
def hacer_app(monkeypatch):
    """Factoría de MacetaApp sin red ni timers.

    Devuelve una función: `app = hacer_app()`. Se puede llamar varias
    veces en el mismo test para simular «cerrar y reabrir Maceta» y
    comprobar qué sobrevive en disco.
    """
    import tkinter as tk
    import maceta

    monkeypatch.setattr(maceta.MacetaApp, "_start_activity_poller",
                        _sin_poller)
    monkeypatch.setattr(maceta.MacetaApp, "_startup_update_check",
                        lambda self: None)
    monkeypatch.setattr(maceta.MacetaApp, "_restore_queue",
                        lambda self: None)
    monkeypatch.setattr(maceta.MacetaApp, "_show_whats_new_if_updated",
                        lambda self: None)
    # Sin grabs: si no, un diálogo de un test secuestra el ratón y el
    # teclado de quien esté usando el Mac mientras corre la suite.
    monkeypatch.setattr(tk.Toplevel, "grab_set", lambda self: None)
    _invisibles(monkeypatch)

    vivas = []

    def _hacer(visible=False):
        try:
            app = maceta.MacetaApp()
        except tk.TclError as e:          # sin display (CI headless)
            pytest.skip(f"Tk no disponible: {e}")
        vivas.append(app)
        if not visible:
            _esconder(app)
        app.update()
        return app

    yield _hacer

    for app in vivas:
        try:
            app.destroy()
        except Exception:
            pass


@pytest.fixture
def app(hacer_app):
    """Una MacetaApp ya construida y actualizada."""
    return hacer_app()
