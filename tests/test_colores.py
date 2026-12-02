"""Los colores: que se puedan cambiar TODOS y que se guarden.

El panel de carpetas compartía el estilo de Treeview con la tabla, así
que no había forma de darle otro fondo ni otro color de letra — y el
editor solo enseñaba 7 de los 25 colores que existen, con lo cual el
resto eran inalcanzables para quien usa Maceta.
"""

import maceta


CLAVES = {k for k, _l, _d in maceta.COLOR_SPEC}


# ---------- El catálogo ----------

def test_ningun_color_se_queda_fuera_del_editor():
    en_secciones = [k for _t, claves in maceta.COLOR_SECTIONS for k in claves]
    assert set(en_secciones) == CLAVES, (
        f"sin sección: {CLAVES - set(en_secciones)}; "
        f"inventados: {set(en_secciones) - CLAVES}")
    assert len(en_secciones) == len(set(en_secciones)), "hay claves repetidas"


def test_el_panel_de_carpetas_tiene_sus_propios_colores():
    for clave in ("folder_bg", "folder_fg", "folder_hasfake", "folder_pend",
                  "folder_clean", "folder_sel_bg", "folder_sel_fg"):
        assert clave in CLAVES, f"falta {clave}"


def test_todos_los_colores_por_defecto_son_hex():
    for clave, _label, default in maceta.COLOR_SPEC:
        assert default.startswith("#") and len(default) == 7, clave


def test_los_defaults_salen_si_no_hay_nada_guardado():
    colores = maceta.load_colors()
    assert set(colores) == CLAVES
    assert colores["folder_fg"] == "#000000"


def test_se_guardan_y_se_releen():
    maceta.save_colors({**maceta.load_colors(), "folder_fg": "#ff00ff"})
    assert maceta.load_colors()["folder_fg"] == "#ff00ff"


# ---------- Aplicados a la ventana ----------

def test_el_panel_de_carpetas_usa_su_propio_estilo(app):
    assert str(app.folder_tree.cget("style")) == "Carpetas.Treeview"


def test_cambiar_el_color_del_panel_no_toca_la_tabla(app):
    import tkinter.ttk as ttk

    app.colors["folder_bg"] = "#102030"
    app.colors["folder_fg"] = "#a0b0c0"
    app._apply_colors()
    app.update()

    estilo = ttk.Style(app)
    assert estilo.lookup("Carpetas.Treeview", "background") == "#102030"
    assert estilo.lookup("Carpetas.Treeview", "foreground") == "#a0b0c0"
    assert estilo.lookup("Treeview", "background") == app.colors["tree_bg"]


def test_una_carpeta_con_pendientes_tiene_su_color(app, tmp_path):
    biblioteca = tmp_path / "MUSICA"
    (biblioteca / "sub").mkdir(parents=True)
    app.folder.set(str(biblioteca))
    fila = {"path": str(biblioteca / "sub" / "x.mp3"), "name": "x.mp3",
            "verdict": "", "analyzed": False, "slsk_status": "",
            "codec": "MP3", "bitrate_kbps": 320, "sample_rate": 44100,
            "duration_s": 10.0, "channels": 2, "bpm": None,
            "cutoff_hz": None, "detail": "", "freqs": None,
            "psd_db": None, "sr_used": None}
    app.rows_by_iid["I1"] = fila

    app._rebuild_folder_tree()
    app.update()

    tags = []
    for iid in app._folder_paths:
        tags.extend(app.folder_tree.item(iid, "tags"))
    assert "pend" in tags, "una carpeta sin analizar debe ir en su color"


def test_una_carpeta_con_fakes_manda_sobre_pendientes(app, tmp_path):
    biblioteca = tmp_path / "MUSICA"
    (biblioteca / "sub").mkdir(parents=True)
    app.folder.set(str(biblioteca))
    base = {"name": "x.mp3", "slsk_status": "", "codec": "MP3",
            "bitrate_kbps": 320, "sample_rate": 44100, "duration_s": 10.0,
            "channels": 2, "bpm": None, "cutoff_hz": None, "detail": "",
            "freqs": None, "psd_db": None, "sr_used": None}
    app.rows_by_iid["I1"] = {**base, "path": str(biblioteca / "sub" / "a.mp3"),
                             "verdict": "FAKE", "analyzed": True}
    app.rows_by_iid["I2"] = {**base, "path": str(biblioteca / "sub" / "b.mp3"),
                             "verdict": "", "analyzed": False}

    app._rebuild_folder_tree()
    app.update()

    sub_iid = [i for i, p in app._folder_paths.items()
               if p.endswith("sub")][0]
    assert "hasfake" in app.folder_tree.item(sub_iid, "tags")


# ---------- El editor ----------

def test_el_editor_tiene_una_muestra_por_color(app):
    dlg = maceta.ColorEditorDialog(app)
    app.update()

    assert set(dlg._swatches) == CLAVES
    dlg.destroy()


def test_cambiar_un_color_se_aplica_y_se_guarda(app, monkeypatch):
    dlg = maceta.ColorEditorDialog(app)
    monkeypatch.setattr(maceta.colorchooser, "askcolor",
                        lambda *a, **k: ((1, 2, 3), "#010203"))

    dlg._pick("folder_fg")
    app.update()

    assert app.colors["folder_fg"] == "#010203"
    assert maceta.load_colors()["folder_fg"] == "#010203"
    assert str(dlg._swatches["folder_fg"].cget("bg")) == "#010203"
    dlg.destroy()


def test_cancelar_el_selector_no_cambia_nada(app, monkeypatch):
    dlg = maceta.ColorEditorDialog(app)
    antes = app.colors["folder_fg"]
    monkeypatch.setattr(maceta.colorchooser, "askcolor",
                        lambda *a, **k: (None, None))

    dlg._pick("folder_fg")

    assert app.colors["folder_fg"] == antes
    dlg.destroy()


def test_restaurar_defaults_los_devuelve_todos(app, monkeypatch):
    maceta.save_colors({**maceta.load_colors(), "folder_fg": "#ff00ff",
                        "tree_bg": "#111111"})
    app.colors = maceta.load_colors()
    dlg = maceta.ColorEditorDialog(app)
    monkeypatch.setattr(maceta.messagebox, "askyesno", lambda *a, **k: True)

    dlg._reset()
    app.update()

    assert app.colors["folder_fg"] == "#000000"
    assert maceta.load_colors()["tree_bg"] == "#ffffff"
    dlg.destroy()


def test_cerrar_el_editor_suelta_la_rueda_del_raton(app):
    """El scroll se engancha con bind_all: si no se suelta, la rueda
    sigue intentando mover una ventana que ya no existe."""
    dlg = maceta.ColorEditorDialog(app)
    app.update()
    dlg.destroy()
    app.update()

    app.event_generate("<MouseWheel>", delta=-1)   # no debe lanzar
    assert app.winfo_exists()
