"""Lo que Maceta tiene que recordar entre sesiones.

Aquí viven las regresiones de verdad: cada bug de «se me ha olvidado lo
que tenía» que ha llegado desde los Macs de pruebas deja un test con el
nombre de lo que el usuario vio.
"""

import json

import pytest

import maceta


def _en_disco(clave):
    """Valor que hay AHORA mismo en el config, sin cachés de por medio."""
    cfg = json.loads(maceta.CONFIG_PATH.read_text(encoding="utf-8"))
    return (cfg.get("user_state") or {}).get(clave)


def _escribir_estado(**kv):
    maceta.save_user_state(kv)


# ---------- Carpeta de la biblioteca (v0.5.1) ----------

def test_arrancar_no_borra_la_carpeta_guardada(tmp_path, hacer_app):
    """v0.5.1: _save_current_state corría al construir la UI, cuando el
    StringVar de la carpeta aún está vacío, y dejaba last_folder="" en
    disco. Si la app moría ahí (o abrías una segunda), al reabrir salía
    la biblioteca en blanco."""
    musica = tmp_path / "MUSICA"
    musica.mkdir()
    _escribir_estado(last_folder=str(musica))

    hacer_app()

    assert _en_disco("last_folder") == str(musica)


def test_guardar_estado_con_la_carpeta_vacia_no_la_pisa(tmp_path, hacer_app):
    musica = tmp_path / "MUSICA"
    musica.mkdir()
    _escribir_estado(last_folder=str(musica))
    app = hacer_app()

    app.folder.set("")
    app._save_current_state()

    assert _en_disco("last_folder") == str(musica)


def test_elegir_otra_carpeta_si_la_cambia(tmp_path, hacer_app):
    otra = tmp_path / "OTRA"
    otra.mkdir()
    app = hacer_app()

    app.folder.set(str(otra))
    app._save_current_state()

    assert _en_disco("last_folder") == str(otra)


def test_vaciar_la_lista_si_borra_la_carpeta(tmp_path, hacer_app,
                                             monkeypatch):
    """La única vía que debe dejar last_folder vacío es a propósito."""
    musica = tmp_path / "MUSICA"
    musica.mkdir()
    _escribir_estado(last_folder=str(musica))
    app = hacer_app()
    app.folder.set(str(musica))
    app.rows_by_iid["I1"] = {"name": "x", "path": str(musica / "x.mp3")}
    monkeypatch.setattr(maceta.messagebox, "askyesno", lambda *a, **k: True)

    app.on_clear_library()

    assert app.folder.get() == ""
    assert _en_disco("last_folder") == ""


def test_al_reabrir_se_restaura_la_carpeta(tmp_path, hacer_app, monkeypatch):
    musica = tmp_path / "MUSICA"
    musica.mkdir()
    _escribir_estado(last_folder=str(musica), restore_last_folder=True)
    app = hacer_app()
    escaneadas = []
    monkeypatch.setattr(app, "_scan_folder",
                        lambda d, *a, **k: escaneadas.append(d))

    app._restore_last_folder()
    app.update()

    assert app.folder.get() == str(musica)
    assert escaneadas and escaneadas[0] == str(musica)


def test_no_restaura_la_carpeta_si_la_preferencia_esta_off(tmp_path,
                                                           hacer_app):
    musica = tmp_path / "MUSICA"
    musica.mkdir()
    _escribir_estado(last_folder=str(musica), restore_last_folder=False)
    app = hacer_app()

    app._restore_last_folder()

    assert app.folder.get() == ""


# ---------- Divisores de panel (v0.5.0) ----------

def _panel_actividad(app):
    app.notebook.select(1)
    app.update()
    app.update_idletasks()
    return app._activity_top_panes


def test_el_divisor_se_queda_donde_lo_dejas(app):
    """v0.5.0: _save_layout guardaba en disco pero no en memoria, así que
    volver a la pestaña reponía las posiciones del arranque."""
    panel = _panel_actividad(app)
    panel.sashpos(0, 480)
    app.update()
    app._save_layout()

    app.notebook.select(0)
    app.update()
    app.notebook.select(1)
    app.update()
    app._apply_saved_sashes()
    app.update()

    assert abs(panel.sashpos(0) - 480) <= 2


def test_arrastrar_y_cambiar_de_pestana_de_inmediato_no_lo_pierde(app):
    """El guardado va con debounce de 1200 ms: cambiar de pestaña justo
    después tiene que vaciar la cola antes de recolocar nada."""
    panel = _panel_actividad(app)
    panel.sashpos(0, 455)
    app.update()
    app._schedule_layout_save()     # lo que hace soltar el ratón

    app._on_tab_layout()
    app.update()
    app._apply_saved_sashes()
    app.update()

    assert abs(panel.sashpos(0) - 455) <= 2
    assert abs(app._user_state["sash"]["actividad_top"][0] - 455) <= 2


def test_el_divisor_sobrevive_a_reiniciar(hacer_app):
    app = hacer_app()
    panel = _panel_actividad(app)
    panel.sashpos(0, 500)
    app.update()
    app._save_layout()
    app.destroy()

    assert abs(_en_disco("sash")["actividad_top"][0] - 500) <= 2

    app2 = hacer_app()
    assert abs(app2._user_state["sash"]["actividad_top"][0] - 500) <= 2


def test_no_se_guarda_un_divisor_que_aplasta_un_panel(app):
    """Un panel de una pestaña nunca mostrada mide 1 px: guardar eso
    dejaba Búsquedas y Resultados invisibles al reabrir."""
    panel = _panel_actividad(app)
    assert app._measure_sashes(panel) is not None

    class Falso:
        def cget(self, _):
            return "horizontal"

        def winfo_width(self):
            return 10

        def winfo_height(self):
            return 10

        def sashpos(self, i):
            return 1

    assert app._measure_sashes(Falso()) is None


# ---------- Anchos de columna ----------

def test_los_anchos_de_columna_sobreviven_a_reiniciar(hacer_app):
    app = hacer_app()
    app.search_tree.column("query", width=333)
    app.results_tree.column("user", width=222)
    app._save_column_widths()
    app.destroy()

    guardado = _en_disco("column_widths")
    assert guardado["search_tree"]["query"] == 333
    assert guardado["results_tree"]["user"] == 222

    app2 = hacer_app()
    assert app2.search_tree.column("query", "width") == 333
    assert app2.results_tree.column("user", "width") == 222


def test_resetear_anchos_los_devuelve_al_default(hacer_app):
    app = hacer_app()
    app.search_tree.column("query", width=333)
    app._save_column_widths()
    app.destroy()

    maceta.save_user_state({"column_widths": {}})

    app2 = hacer_app()
    assert app2.search_tree.column("query", "width") != 333


# ---------- Ventana y pestaña ----------

def test_la_geometria_y_la_pestana_se_guardan(app):
    app.notebook.select(2)
    app.update()
    app._save_layout()

    assert _en_disco("active_tab") == 2
    assert "x" in (_en_disco("window_geometry") or "")


def test_una_geometria_de_un_monitor_que_ya_no_esta_se_ignora(hacer_app):
    maceta.save_user_state({"window_geometry": "900x500+9000+9000"})
    app = hacer_app()

    app._restore_layout()
    app.update()

    # Se respeta el tamaño pero la ventana no se va fuera de la pantalla
    assert app.winfo_x() < app.winfo_screenwidth()


# ---------- Preferencias en bloque ----------

#: Valores distintos del default para las claves con dominio cerrado
#: (las que no se pueden generar solas a partir del tipo).
ALTERNATIVOS_STR = {
    "active_bucket":  "fakes",
    "query_mode":     "tags",
    "results_sort":   "br",
    "search_formats": "flac,mp3",
    "sub_strictness": "estricto",
    "scan_mode":      "rapido",
    "font_family":    "Helvetica",
}

#: Claves que no son preferencias sino estado estructural: tienen sus
#: propios tests arriba.
NO_SON_PREFERENCIAS = {
    "last_folder", "column_widths", "window_geometry", "active_tab",
    "sash", "recent_folders", "banned_peers", "peer_strikes",
    "font_sizes", "compact_cols", "tree_row_factor",
}


def _alternativo(clave, default):
    if clave in ALTERNATIVOS_STR:
        return ALTERNATIVOS_STR[clave]
    if isinstance(default, bool):
        return not default
    if isinstance(default, int):
        return default + 7
    if isinstance(default, float):
        return round(default / 2, 3)
    return None


def _preferencias_simples():
    for clave, default in maceta.USER_STATE_DEFAULTS.items():
        if clave in NO_SON_PREFERENCIAS:
            continue
        alt = _alternativo(clave, default)
        if alt is not None:
            yield clave, alt


def test_ninguna_preferencia_se_pierde_al_guardar(hacer_app):
    """El bug de last_folder era un caso particular de esto: una var que
    se guarda antes de estar poblada vuelve al default. Se comprueba de
    golpe para TODAS las preferencias."""
    esperado = dict(_preferencias_simples())
    maceta.save_user_state(esperado)

    app = hacer_app()
    app._save_current_state()

    malas = {}
    for clave, valor in esperado.items():
        visto = _en_disco(clave)
        if clave == "search_formats":
            if set(str(visto).split(",")) != set(valor.split(",")):
                malas[clave] = (valor, visto)
        elif visto != valor:
            malas[clave] = (valor, visto)
    assert not malas, f"preferencias que no sobreviven al guardado: {malas}"


def test_las_preferencias_vuelven_a_la_ui_al_reabrir(hacer_app):
    esperado = dict(_preferencias_simples())
    maceta.save_user_state(esperado)

    app = hacer_app()

    assert app.force_320_var.get() == esperado["force_320"]
    assert app.substitute_var.get() == esperado["substitute"]
    assert app.active_bucket.get() == esperado["active_bucket"]
    assert app.query_mode_var.get() == esperado["query_mode"]
    assert int(app.target_bitrate.get()) == esperado["target_bitrate"]
    assert app.sub_strictness_var.get() == esperado["sub_strictness"]


def test_toda_clave_que_se_guarda_tiene_default(app):
    """Una preferencia sin entrada en USER_STATE_DEFAULTS no se lee al
    arrancar: se guardaría y se perdería en silencio."""
    app._save_current_state()
    cfg = json.loads(maceta.CONFIG_PATH.read_text(encoding="utf-8"))
    guardadas = set(cfg["user_state"])
    assert guardadas <= set(maceta.USER_STATE_DEFAULTS), (
        f"sin default: {guardadas - set(maceta.USER_STATE_DEFAULTS)}")


def test_cada_preferencia_de_texto_esta_cubierta():
    """Si alguien añade una preferencia de texto nueva, que se entere de
    que hay que decirle a este fichero qué valor alternativo usar."""
    sin_cubrir = {
        k for k, v in maceta.USER_STATE_DEFAULTS.items()
        if isinstance(v, str) and k not in ALTERNATIVOS_STR
        and k not in NO_SON_PREFERENCIAS
    }
    assert not sin_cubrir, (
        f"añade un valor alternativo en ALTERNATIVOS_STR para: {sin_cubrir}")


# ---------- Config a prueba de balas ----------

def test_un_config_corrupto_no_tumba_el_arranque(hacer_app):
    maceta.CONFIG_PATH.write_text("{esto no es json", encoding="utf-8")
    app = hacer_app()
    assert app.folder.get() == ""


def test_guardar_no_pierde_las_claves_ajenas(app):
    maceta.save_config({**maceta.load_config(), "slskd_api_key": "secreto"})
    app._save_current_state()
    assert maceta.load_config()["slskd_api_key"] == "secreto"


@pytest.mark.parametrize("bucket", maceta.BUCKETS)
def test_cualquier_chip_se_recuerda(bucket, hacer_app):
    app = hacer_app()
    app.active_bucket.set(bucket)
    app.update()
    assert _en_disco("active_bucket") == bucket
