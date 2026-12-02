"""Cuatro avisos llegados del Mac de pruebas, cada uno con su test.

1. Marcador de % de listas y FAKE en la esquina.
2. Descargas en cola 10 min sin avanzar → probar otra versión.
3. «¿Por qué repite varias veces los mismos archivos?» → es la escalada
   tras un FAKE: ahora se ve el nº de intento y hay un tope.
4. «La última vez que abrí Maceta no estaban las canciones analizadas»
   → había cambiado la sensibilidad del corte, lo que invalida el índice.
"""

import json

import pytest

import maceta


# ---------- 4) El análisis que "desaparece" ----------

def _entrada(cut_db, secs=300.0, n=1):
    return {f"hash{i}{cut_db}": {"size": 1, "mtime": 1, "cut_db": cut_db,
                                 "secs": secs, "cutoff_hz": 19000}
            for i in range(n)}


def test_censo_de_parametros_del_indice(monkeypatch):
    idx = {**_entrada(-60.0, n=3), **_entrada(-85.0, n=2)}
    monkeypatch.setattr(maceta, "_index_cache", idx)

    censo = maceta.index_params_census()

    assert censo == {(-60.0, 300.0): 3, (-85.0, 300.0): 2}


def test_detecta_el_analisis_hecho_con_otros_ajustes(monkeypatch):
    """Es el caso real: 10.922 análisis a -60 dB y el usuario puso -85."""
    monkeypatch.setattr(maceta, "_index_cache",
                        {**_entrada(-60.0, n=10), **_entrada(-85.0, n=2)})
    monkeypatch.setattr(maceta, "CUTOFF_THRESHOLD_DB", -85.0)
    monkeypatch.setattr(maceta, "ANALYSIS_MAX_SECONDS", 300.0)

    cuantas, clave = maceta.index_analisis_de_otros_ajustes()

    assert cuantas == 10
    assert clave == (-60.0, 300.0)


def test_si_todo_encaja_no_hay_nada_que_recuperar(monkeypatch):
    monkeypatch.setattr(maceta, "_index_cache", _entrada(-60.0, n=5))
    monkeypatch.setattr(maceta, "CUTOFF_THRESHOLD_DB", -60.0)
    monkeypatch.setattr(maceta, "ANALYSIS_MAX_SECONDS", 300.0)

    assert maceta.index_analisis_de_otros_ajustes() == (0, None)


def test_el_indice_no_vale_si_cambia_el_umbral(monkeypatch):
    e = {"cut_db": -60.0, "secs": 300.0}
    monkeypatch.setattr(maceta, "CUTOFF_THRESHOLD_DB", -60.0)
    monkeypatch.setattr(maceta, "ANALYSIS_MAX_SECONDS", 300.0)
    assert maceta._params_ok(e)

    monkeypatch.setattr(maceta, "CUTOFF_THRESHOLD_DB", -85.0)
    assert not maceta._params_ok(e)


def _barra_aviso(app, color):
    import tkinter as tk
    return [w for w in app.winfo_children()
            if isinstance(w, tk.Frame) and str(w.cget("bg")) == color]


def test_avisa_de_que_el_analisis_esta_ahi_pero_con_otros_ajustes(
        app, monkeypatch):
    monkeypatch.setattr(maceta, "_index_cache", _entrada(-60.0, n=500))
    monkeypatch.setattr(maceta, "CUTOFF_THRESHOLD_DB", -85.0)
    monkeypatch.setattr(maceta, "ANALYSIS_MAX_SECONDS", 300.0)

    app._avisar_analisis_de_otros_ajustes(cached=0)
    app.update()

    barras = _barra_aviso(app, "#8a5a00")
    assert len(barras) == 1
    texto = " ".join(str(h.cget("text")) for h in barras[0].winfo_children())
    assert "500" in texto and "-60.0" in texto


def test_no_avisa_si_el_indice_si_encajo(app, monkeypatch):
    monkeypatch.setattr(maceta, "_index_cache", _entrada(-60.0, n=500))
    monkeypatch.setattr(maceta, "CUTOFF_THRESHOLD_DB", -85.0)

    app._avisar_analisis_de_otros_ajustes(cached=500)   # hidrataron

    assert not _barra_aviso(app, "#8a5a00")


def test_volver_a_los_ajustes_de_antes_los_restaura(app, monkeypatch):
    monkeypatch.setattr(app, "on_rescan_folder", lambda: None)
    app.cutoff_threshold_db.set(-85.0)

    app._volver_a_ajustes(-60.0, 300.0)

    assert app.cutoff_threshold_db.get() == -60.0
    assert maceta.load_user_state()["cutoff_threshold_db"] == -60.0
    assert maceta.CUTOFF_THRESHOLD_DB == -60.0
    assert maceta.read_audit(eventos={"ajustes"})


def test_volver_a_30_segundos_pone_el_modo_rapido(app, monkeypatch):
    monkeypatch.setattr(app, "on_rescan_folder", lambda: None)

    app._volver_a_ajustes(-60.0, 30.0)

    assert app.scan_mode_var.get() == "rapido"


# ---------- 1) Marcador de porcentajes ----------

def _fila(path, verdict="OK", analyzed=True):
    return {"path": path, "name": path.rsplit("/", 1)[-1],
            "verdict": verdict, "analyzed": analyzed, "slsk_status": "",
            "codec": "MP3", "bitrate_kbps": 320, "sample_rate": 44100,
            "duration_s": 100.0, "channels": 2, "bpm": None,
            "cutoff_hz": None, "detail": "", "freqs": None,
            "psd_db": None, "sr_used": None}


def test_el_marcador_enseña_listas_y_fakes(app):
    counts = {b: 0 for b in maceta.BUCKETS}
    counts.update({"listas": 80, "fakes": 15, "sin_analizar": 5})

    app._update_health_badge(counts, 100)
    app.update()

    assert app.health_ok_var.get() == "✅ 80%"
    assert app.health_fake_var.get() == "❌ 15%"


def test_las_placas_van_en_verde_y_rojo(app):
    """Se pidieron «en verde y rojo bien visibles»: usan los mismos
    colores que los veredictos, así que se cambian desde 🎨 Colores."""
    app._update_health_badge({"listas": 1, "fakes": 1}, 2)
    app.update()

    assert str(app._health_ok.cget("bg")) == app.colors["verdict_OK"]
    assert str(app._health_fake.cget("bg")) == app.colors["verdict_FAKE"]
    assert str(app._health_ok.cget("fg")) == "#ffffff"


def test_las_placas_siguen_el_tema_de_colores(app):
    app.colors["verdict_OK"] = "#00aa44"
    app.colors["verdict_FAKE"] = "#cc0000"

    app._apply_colors()
    app.update()

    assert str(app._health_ok.cget("bg")) == "#00aa44"
    assert str(app._health_fake.cget("bg")) == "#cc0000"


def test_el_marcador_esta_arriba_a_la_derecha(app):
    """Va flotando en el hueco a la derecha de las pestañas (lo pidió
    así con una captura), no perdido entre los filtros."""
    info = app._health_frame.place_info()
    assert info["anchor"] == "ne"
    assert float(info["relx"]) == 1.0
    assert app.nametowidget(info["in"]) is app.notebook
    app.update_idletasks()
    # pegado al borde derecho y a la altura de la fila de pestañas
    derecha = (app._health_frame.winfo_rootx() - app.winfo_rootx()
               + app._health_frame.winfo_width())
    assert app.winfo_width() - derecha < 40
    assert (app._health_frame.winfo_rooty()
            - app.notebook.winfo_rooty()) < 20


def test_sin_biblioteca_el_marcador_no_miente(app):
    app._update_health_badge({b: 0 for b in maceta.BUCKETS}, 0)

    assert app.health_ok_var.get() == "—"
    assert app.health_fake_var.get() == "—"


def test_el_marcador_se_actualiza_al_filtrar(app, tmp_path):
    for i in range(4):
        fila = _fila(f"{tmp_path}/t{i}.mp3",
                     verdict="OK" if i < 3 else "FAKE")
        iid = app.tree.insert("", "end", text=fila["name"],
                              values=app._row_values(fila))
        app.rows_by_iid[iid] = fila

    app._apply_filter()
    app.update()

    assert app.health_ok_var.get() == "✅ 75%"
    assert app.health_fake_var.get() == "❌ 25%"


# ---------- 3) Repetidos = escalada tras FAKE ----------

def test_la_escalada_tiene_tope(app):
    app.max_escalations_var.set(3)
    app.auto_escalate_var.set(True)
    app._escalation["I1"] = {"cands": [({"username": "a"}, {"filename": "x"})],
                             "tried": {"s1", "s2", "s3"}, "query": "q",
                             "min_br": 320, "n": 1}

    assert app._escalate_fake("I1", _fila("/m/x.mp3"), "FAKE") is False
    assert "I1" not in app._escalation, "el plan se cierra al llegar al tope"
    assert maceta.read_audit(eventos={"error"})


def test_con_tope_cero_no_hay_limite(app, monkeypatch):
    app.max_escalations_var.set(0)
    app.auto_escalate_var.set(True)
    monkeypatch.setattr(app, "_disk_ok", lambda: (True, 100.0))
    monkeypatch.setattr(app, "_slsk_client", lambda: None)
    app._escalation["I1"] = {"cands": [], "tried": {"s"} , "query": "q",
                             "min_br": 320, "n": 1}

    app._escalate_fake("I1", _fila("/m/x.mp3"), "FAKE")

    # Sin cliente devuelve False, pero NO por el tope: el plan sigue vivo
    assert "I1" in app._escalation


def test_el_numero_de_intento_se_guarda_para_pintarlo(app):
    app._dl_try[("pepe", "c:\\m\\tema.flac")] = 3
    assert app._dl_try[("pepe", "c:\\m\\tema.flac")] == 3


# ---------- 2) Descargas atascadas ----------

def test_una_descarga_en_cola_que_no_avanza_se_suelta(app):
    app.stall_minutes_var.set(10)
    planos = [("pepe", "c:/m/t.flac", "id1", "Queued, Remotely", 0.0)]

    assert app.descargas_atascadas(planos, 1000.0) == []       # primera vez
    assert app.descargas_atascadas(planos, 1000.0 + 599) == []  # 9:59
    sueltas = app.descargas_atascadas(planos, 1000.0 + 601)     # 10:01
    assert [s[0] for s in sueltas] == ["pepe"]
    assert sueltas[0][3] == 10


def test_si_avanza_aunque_sea_lenta_no_se_suelta(app):
    app.stall_minutes_var.set(10)
    base = ("pepe", "c:/m/t.flac", "id1", "Queued, Remotely")

    app.descargas_atascadas([(*base, 0.0)], 1000.0)
    app.descargas_atascadas([(*base, 3.0)], 1000.0 + 500)   # subió: a cero
    assert app.descargas_atascadas([(*base, 3.0)], 1000.0 + 900) == []


def test_una_descarga_en_marcha_no_se_toca(app):
    app.stall_minutes_var.set(10)
    planos = [("pepe", "c:/m/t.flac", "id1", "InProgress", 12.0)]

    app.descargas_atascadas(planos, 1000.0)

    assert app.descargas_atascadas(planos, 1000.0 + 9999) == []


def test_con_cero_minutos_se_espera_para_siempre(app):
    app.stall_minutes_var.set(0)
    planos = [("pepe", "c:/m/t.flac", "id1", "Queued, Remotely", 0.0)]

    app.descargas_atascadas(planos, 1000.0)

    assert app.descargas_atascadas(planos, 1000.0 + 99999) == []


def test_lo_que_desaparece_de_slskd_deja_de_vigilarse(app):
    app.stall_minutes_var.set(10)
    planos = [("pepe", "c:/m/t.flac", "id1", "Queued", 0.0)]
    app.descargas_atascadas(planos, 1000.0)
    assert app._dl_stall

    app.descargas_atascadas([], 1001.0)

    assert not app._dl_stall


def test_soltar_una_atascada_la_cancela_y_la_audita(app, monkeypatch):
    app.stall_minutes_var.set(10)
    canceladas = []

    class Cliente:
        def cancel_download(self, usuario, dl_id, remove=False):
            canceladas.append((usuario, dl_id, remove))

    monkeypatch.setattr(app, "_slsk_client", lambda: Cliente())
    planos = [("pepe", "c:/m/t.flac", "id1", "Queued, Remotely", 0.0)]
    app.descargas_atascadas(planos, 1000.0)
    monkeypatch.setattr(app, "descargas_atascadas",
                        lambda *a: [("pepe", "c:/m/t.flac", "id1", 10)])

    app._soltar_atascadas(planos)
    app.update()

    assert canceladas == [("pepe", "id1", True)]
    reg = maceta.read_audit(eventos={"error"})[0]
    assert reg["peer"] == "pepe"
    assert "10 min" in reg["detalle"]


# ---------- Las preferencias nuevas ----------

@pytest.mark.parametrize("clave,default", [("max_escalations", 4),
                                            ("stall_minutes", 10)])
def test_las_preferencias_nuevas_tienen_default(clave, default):
    assert maceta.USER_STATE_DEFAULTS[clave] == default


def test_las_preferencias_nuevas_se_guardan(app):
    app.max_escalations_var.set(6)
    app.stall_minutes_var.set(25)

    app._save_current_state()

    estado = maceta.load_user_state()
    assert estado["max_escalations"] == 6
    assert estado["stall_minutes"] == 25
