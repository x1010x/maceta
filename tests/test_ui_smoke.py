"""Smoke de la interfaz: que todo se construye y se abre sin petar.

No comprueba que las ventanas se vean bonitas — comprueba que ninguna
refactorización ha dejado un `self.algo` que ya no existe, que es la
forma en la que se rompe un fichero de 12.000 líneas con toda la UI
dentro. Un AttributeError en el constructor de un diálogo es un crash en
las manos del usuario.
"""

import tkinter as tk

import numpy as np
import pytest

import maceta


PESTANAS = ["Biblioteca", "Actividad Soulseek", "Descargas", "Mensajes",
            "Estadísticas", "Wishlist"]

TABLAS = ["tree", "search_tree", "results_tree", "dl_tree", "dl_files_tree",
          "folder_tree", "stats_tree", "wish_tree", "msg_tree"]


# ---------- La ventana principal ----------

def test_la_app_arranca(app):
    assert app.title().startswith("Maceta")
    assert app.winfo_exists()


def test_estan_todas_las_pestanas(app):
    titulos = [app.notebook.tab(i, "text") for i in
               range(app.notebook.index("end"))]
    for nombre in PESTANAS:
        assert any(nombre in t for t in titulos), f"falta la pestaña {nombre}"


@pytest.mark.parametrize("indice", range(len(PESTANAS)))
def test_se_puede_abrir_cada_pestana(app, indice):
    app.notebook.select(indice)
    app.update()
    assert app.notebook.index(app.notebook.select()) == indice


@pytest.mark.parametrize("tabla", TABLAS)
def test_estan_todas_las_tablas(app, tabla):
    arbol = getattr(app, tabla, None)
    assert arbol is not None, f"no existe self.{tabla}"
    assert arbol.winfo_exists()


def test_cada_columna_tiene_cabecera(app):
    for nombre in TABLAS:
        arbol = getattr(app, nombre)
        for col in arbol["columns"]:
            assert arbol.heading(col, "text") != "", (
                f"{nombre}.{col} sin cabecera")


def test_las_tablas_con_ancho_recordado_existen(app):
    """_tracked_trees nombra tablas por string: si alguna se renombra, el
    recuerdo de anchos deja de funcionar en silencio."""
    seguidas = app._tracked_trees()
    assert set(seguidas) == {"tree", "search_tree", "results_tree",
                             "dl_tree", "dl_files_tree"}


def test_los_paneles_recordados_existen(app):
    assert set(app._panes()) == {"biblioteca", "mensajes", "actividad",
                                 "actividad_top"}


# ---------- Menús ----------

def _recorrer_menu(menu, ruta=""):
    """(etiqueta, comando) de cada entrada, entrando en los submenús."""
    for i in range(menu.index("end") + 1 if menu.index("end") is not None
                   else 0):
        tipo = menu.type(i)
        if tipo in ("separator", "tearoff"):
            continue
        etiqueta = menu.entrycget(i, "label")
        if tipo == "cascade":
            hijo = menu.nametowidget(menu.entrycget(i, "menu"))
            yield from _recorrer_menu(hijo, f"{ruta}{etiqueta} → ")
            continue
        if str(menu.entrycget(i, "state")) == "disabled":
            continue        # placeholders tipo "(ninguna todavía)"
        yield f"{ruta}{etiqueta}", menu.entrycget(i, "command")


def test_todas_las_entradas_de_menu_apuntan_a_algo(app):
    barra = app.nametowidget(app.cget("menu"))
    entradas = list(_recorrer_menu(barra))
    assert len(entradas) > 20, "la barra de menús se ha quedado corta"
    huerfanas = [etiqueta for etiqueta, cmd in entradas if not cmd]
    assert not huerfanas, f"entradas de menú sin comando: {huerfanas}"


def test_los_atajos_de_teclado_estan_vivos(app):
    """Tk traduce Command a Mod1: Cmd+O (abrir carpeta), Cmd+R (analizar),
    Cmd+D (buscar en Soulseek), Cmd+F (filtrar)…"""
    atajos = app.bind_all()
    for seq in ("<Mod1-Key-o>", "<Mod1-Key-r>", "<Mod1-Key-d>",
                "<Mod1-Key-f>", "<Mod1-Key-e>", "<Mod1-Key-s>"):
        assert seq in atajos, f"se ha perdido el atajo {seq}"
    assert "<Key-space>" in app.tree.bind(), "espacio ya no reproduce"


# ---------- Diálogos ----------

def _fila(ruta):
    return {
        "path": str(ruta), "name": ruta.name, "codec": "MP3",
        "bitrate_kbps": 128, "sample_rate": 44100, "duration_s": 180.0,
        "channels": 2, "bpm": 120.0, "cutoff_hz": 15000,
        "verdict": "FAKE", "detail": "Corte 15000 Hz",
        "freqs": np.linspace(0, 22050, 512),
        "psd_db": np.linspace(-10, -90, 512),
        "sr_used": 44100, "analyzed": True,
        "slsk_status": "",
    }


def _png(tmp_path):
    img = tk.PhotoImage(width=8, height=8)
    p = tmp_path / "captura.png"
    img.write(str(p), format="png")
    return p


@pytest.fixture
def respuestas():
    return [{
        "username": "pepe", "hasFreeUploadSlot": True, "uploadSpeed": 900000,
        "queueLength": 0,
        "files": [{"filename": r"C:\m\Artista - Tema.flac", "size": 30_000_000,
                   "bitRate": 1000, "extension": "flac", "length": 180}],
    }]


def _dialogos(app, tmp_path, make_wav, respuestas):
    """(nombre, constructor) de cada ventana que el usuario puede abrir."""
    wav = make_wav("original.wav", seconds=1.0)
    otro = make_wav("descarga.wav", seconds=1.0)
    fila = _fila(wav)
    app.rows_by_iid["I1"] = fila
    return [
        ("ReportDialog",        lambda: maceta.ReportDialog(app)),
        ("DuplicatesDialog",    lambda: maceta.DuplicatesDialog(app)),
        ("SpotifyImportDialog", lambda: maceta.SpotifyImportDialog(app)),
        ("ManualDialog",        lambda: maceta.ManualDialog(app)),
        ("WhatsNewDialog",      lambda: maceta.WhatsNewDialog(
            app, "9.9.9", "## 9.9.9\n\n- algo nuevo\n")),
        ("CompareDialog",       lambda: maceta.CompareDialog(
            app, str(wav), str(otro), lambda *a: None)),
        ("SmartRenameDialog",   lambda: maceta.SmartRenameDialog(
            app, "I1", fila)),
        ("SubstituteTargetDialog", lambda: maceta.SubstituteTargetDialog(
            app, otro)),
        ("ManualSubstituteDialog", lambda: maceta.ManualSubstituteDialog(
            app, "I1", fila)),
        ("OptionsDialog",       lambda: maceta.OptionsDialog(app)),
        ("SearchQueueDialog",   lambda: maceta.SearchQueueDialog(app)),
        ("SoulseekDiagDialog",  lambda: maceta.SoulseekDiagDialog(app)),
        ("BannedPeersDialog",   lambda: maceta.BannedPeersDialog(app)),
        ("ColorEditorDialog",   lambda: maceta.ColorEditorDialog(app)),
        ("SpectrumWindow",      lambda: maceta.SpectrumWindow(app, fila)),
        ("TestsDialog",         lambda: maceta.TestsDialog(
            app, autorun=False)),
        ("ColumnsDialog",       lambda: maceta.ColumnsDialog(app, "biblio")),
        ("AuditDetailDialog",   lambda: maceta.AuditDetailDialog(
            app, {"ts": "2026-11-27T10:00:00", "ev": "descarga",
                  "modo": "auto", "nombre": "Tema.mp3", "peer": "pepe"})),
        ("AuditHistoryDialog",  lambda: maceta.AuditHistoryDialog(
            app, "Tema.mp3", [{"ts": "2026-11-27T10:00:00",
                               "ev": "descarga", "modo": "auto"}])),
        ("ImageAnnotator",      lambda: maceta.ImageAnnotator(
            app, str(_png(tmp_path)), str(tmp_path / "out.png"),
            lambda *a: None)),
    ]


@pytest.mark.parametrize("indice", range(20))
def test_cada_dialogo_se_abre_y_se_cierra(app, tmp_path, make_wav,
                                          respuestas, indice):
    nombre, construir = _dialogos(app, tmp_path, make_wav,
                                  respuestas)[indice]
    ventana = construir()
    app.update()
    assert ventana.winfo_exists(), f"{nombre} no llegó a abrirse"
    ventana.destroy()
    app.update()


MODALES = {"ResearchDialog", "QualityPickerDialog"}


def _cerrar_lo_que_se_abra(app, retardo=250):
    """Los diálogos modales bloquean en su constructor hasta que se
    cierran: esto les da al botón de cerrar desde fuera."""
    def _cerrar():
        for w in app.winfo_children():
            if isinstance(w, tk.Toplevel):
                w.destroy()
    app.after(retardo, _cerrar)


def test_el_rebuscador_se_abre_y_devuelve_vacio_al_cerrarlo(app, tmp_path,
                                                            make_wav):
    wav = make_wav("x.wav", seconds=1.0)
    _cerrar_lo_que_se_abra(app)
    dlg = maceta.ResearchDialog(app, "Artista - Tema", str(wav))
    assert dlg.result is None


def test_el_elector_de_calidad_se_abre_y_devuelve_vacio(app, respuestas):
    _cerrar_lo_que_se_abra(app)
    dlg = maceta.QualityPickerDialog(app, "Artista - Tema", respuestas,
                                     192, None)
    assert dlg.result is None


def test_no_queda_ningun_dialogo_sin_smoke(app, tmp_path, make_wav,
                                           respuestas):
    """Si alguien añade una ventana nueva, que este test le recuerde que
    tiene que entrar en la lista de arriba."""
    declarados = {n for n, _ in _dialogos(app, tmp_path, make_wav,
                                          respuestas)} | MODALES
    en_el_codigo = {
        nombre for nombre, obj in vars(maceta).items()
        if isinstance(obj, type) and issubclass(obj, tk.Toplevel)
        and obj is not tk.Toplevel and obj.__module__ == "maceta"
    }
    assert en_el_codigo <= declarados, (
        f"diálogos sin smoke test: {en_el_codigo - declarados}")


def test_la_lista_parametrizada_cubre_todos(app, tmp_path, make_wav,
                                            respuestas):
    assert len(_dialogos(app, tmp_path, make_wav, respuestas)) == 20


# ---------- Cosas que el usuario toca todo el rato ----------

def test_los_chips_filtran_sin_romper(app, tmp_path):
    for bucket in maceta.BUCKETS:
        app.active_bucket.set(bucket)
        app.update()
    assert app.active_bucket.get() == maceta.BUCKETS[-1]


def test_el_modo_compacto_cambia_las_columnas(app):
    app.compact_cols_var.set(True)
    app._apply_compact_cols()
    app.update()
    compactas = app.tree.cget("displaycolumns")

    app.compact_cols_var.set(False)
    app._apply_compact_cols()
    app.update()
    assert app.tree.cget("displaycolumns") != compactas


def test_subir_y_bajar_la_letra_de_una_tabla(app):
    antes = app.tree.column("#0", "width")
    app._bump_font(lambda: app.tree, "biblioteca", +2)
    app.update()
    app._bump_font(lambda: app.tree, "biblioteca", -2)
    app.update()
    # Lo importante es que no reviente y que la tabla siga viva
    assert app.tree.winfo_exists()
    assert isinstance(antes, int)


def test_los_colores_se_aplican(app):
    app._apply_colors()
    app.update()
    assert app.colors


def test_pintar_una_fila_en_la_tabla(app, tmp_path):
    fila = _fila(tmp_path / "x.mp3")
    valores = app._row_values(fila)
    iid = app.tree.insert("", "end", text=fila["name"], values=valores)
    app.rows_by_iid[iid] = fila
    app.update()
    assert app.tree.exists(iid)
    assert len(valores) == len(app.tree["columns"])


def test_la_barra_de_estado_responde(app):
    app.status.set("probando")
    app.update()
    assert app.status.get() == "probando"


def test_cerrar_la_app_guarda_y_cierra(hacer_app, tmp_path):
    musica = tmp_path / "MUSICA"
    musica.mkdir()
    app = hacer_app()
    app.folder.set(str(musica))
    app.search_tree.column("query", width=321)

    app._on_close()

    estado = maceta.load_user_state()
    assert estado["last_folder"] == str(musica)
    assert estado["column_widths"]["search_tree"]["query"] == 321
    with pytest.raises(tk.TclError):
        app.winfo_exists()      # el intérprete de Tk ya no está
