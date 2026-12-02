"""El registro de auditoría: quién hizo qué, cuándo y si fue automático.

La promesa es fuerte — «se puede auditar todo lo que el programa le ha
hecho a tu música» — así que aquí se comprueba que cada acción que toca
un fichero deja rastro, que el rastro sobrevive al reinicio y que leerlo
nunca puede tumbar la app.
"""

import json

import pytest

import maceta


def _eventos():
    return [json.loads(l) for l in
            maceta.AUDIT_PATH.read_text(encoding="utf-8").splitlines() if l]


# ---------- Escribir ----------

def test_un_evento_se_escribe_con_fecha_y_version():
    maceta.audit("descarga", cancion="/m/Tema.mp3", peer="pepe",
                 detalle="FLAC 28 MB")

    reg = _eventos()[0]
    assert reg["ev"] == "descarga"
    assert reg["cancion"] == "/m/Tema.mp3"
    assert reg["nombre"] == "Tema.mp3"
    assert reg["peer"] == "pepe"
    assert reg["v"] == maceta.VERSION
    assert reg["ts"][:2] == "20" and "T" in reg["ts"]


def test_distingue_lo_automatico_de_lo_que_pediste_tu():
    maceta.audit("sustitucion", cancion="/m/A.mp3", modo="auto")
    maceta.audit("borrado", cancion="/m/B.mp3", modo="manual")

    modos = {r["ev"]: r["modo"] for r in _eventos()}
    assert modos == {"sustitucion": "auto", "borrado": "manual"}


def test_cada_evento_es_una_linea_independiente():
    for i in range(5):
        maceta.audit("descarga", cancion=f"/m/{i}.mp3")
    assert len(_eventos()) == 5


def test_auditar_nunca_lanza_aunque_no_se_pueda_escribir(monkeypatch):
    monkeypatch.setattr(maceta, "AUDIT_PATH",
                        maceta.AUDIT_PATH / "imposible" / "x.jsonl")
    maceta.audit("descarga", cancion="/m/Tema.mp3")   # no debe explotar


def test_el_detalle_largo_se_recorta():
    maceta.audit("error", detalle="x" * 2000)
    assert len(_eventos()[0]["detalle"]) <= 400


def test_los_eventos_conocidos_tienen_etiqueta():
    for clave in ("descarga", "sustitucion", "borrado", "conversion",
                  "verificada", "desmarcada", "arranque", "cierre"):
        assert clave in maceta.AUDIT_EVENTS
    assert maceta.audit_label({"ev": "descarga"}).endswith("Descarga")


# ---------- Leer ----------

def test_se_lee_del_mas_nuevo_al_mas_viejo():
    maceta.audit("descarga", cancion="/m/vieja.mp3")
    maceta.audit("descarga", cancion="/m/nueva.mp3")

    regs = maceta.read_audit()
    assert regs[0]["nombre"] == "nueva.mp3"


def test_filtrar_por_tipo_de_evento():
    maceta.audit("descarga", cancion="/m/A.mp3")
    maceta.audit("borrado", cancion="/m/B.mp3")

    assert len(maceta.read_audit(eventos={"borrado"})) == 1


def test_filtrar_por_cancion_para_auditar_una_sola():
    maceta.audit("descarga", cancion="/m/A.mp3")
    maceta.audit("sustitucion", cancion="/m/A.mp3")
    maceta.audit("descarga", cancion="/m/B.mp3")

    historial = maceta.read_audit(cancion="/m/A.mp3")
    assert len(historial) == 2
    assert {r["ev"] for r in historial} == {"descarga", "sustitucion"}


def test_buscar_por_texto_mira_nombre_peer_y_detalle():
    maceta.audit("descarga", cancion="/m/Tema.mp3", peer="pepito")
    maceta.audit("descarga", cancion="/m/Otra.mp3", peer="juan")

    assert len(maceta.read_audit(texto="pepito")) == 1
    assert len(maceta.read_audit(texto="otra")) == 1


def test_filtrar_por_fecha():
    maceta.AUDIT_PATH.write_text(
        json.dumps({"ts": "2020-01-01T10:00:00", "ev": "descarga"}) + "\n"
        + json.dumps({"ts": "2099-01-01T10:00:00", "ev": "descarga"}) + "\n",
        encoding="utf-8")

    assert len(maceta.read_audit(desde="2050-01-01")) == 1


def test_una_linea_corrupta_no_rompe_la_lectura():
    maceta.audit("descarga", cancion="/m/A.mp3")
    with open(maceta.AUDIT_PATH, "a", encoding="utf-8") as fh:
        fh.write("{esto no es json\n")
    maceta.audit("borrado", cancion="/m/B.mp3")

    assert len(maceta.read_audit()) == 2


def test_sin_fichero_devuelve_lista_vacia():
    assert maceta.read_audit() == []


# ---------- Resumen ----------

def test_el_resumen_cuenta_por_evento_dia_hora_y_modo():
    maceta.audit("descarga", cancion="/m/A.mp3", modo="auto", peer="pepe")
    maceta.audit("descarga", cancion="/m/B.mp3", modo="auto", peer="pepe")
    maceta.audit("borrado", cancion="/m/C.mp3", modo="manual")

    st = maceta.audit_stats(maceta.read_audit())
    assert st["total"] == 3
    assert st["por_evento"] == {"descarga": 2, "borrado": 1}
    assert st["por_modo"] == {"auto": 2, "manual": 1}
    assert st["por_peer"] == {"pepe": 2}
    assert sum(st["por_dia"].values()) == 3
    assert sum(st["por_hora"].values()) == 3


# ---------- Que las acciones de verdad dejen rastro ----------

def test_sustituir_deja_rastro_con_el_original_archivado(tmp_path,
                                                         make_wav,
                                                         monkeypatch):
    monkeypatch.setattr(maceta, "ARCHIVE_DIR", tmp_path / "archivo")
    original = tmp_path / "Tema.mp3"
    original.write_bytes(b"mp3 falso")
    nueva = make_wav("descarga.wav", seconds=1.0)

    maceta.substitute_file(str(original), str(nueva),
                           motivo="parecido 93%", modo="auto")

    reg = maceta.read_audit(eventos={"sustitucion"})[0]
    assert reg["cancion"] == str(original)
    assert reg["detalle"] == "parecido 93%"
    assert reg["modo"] == "auto"
    assert "archivo" in reg["archivada"]
    assert reg["nueva"].endswith(".wav")


def test_archivar_a_mano_deja_rastro(app, make_wav, monkeypatch, tmp_path):
    monkeypatch.setattr(maceta, "ARCHIVE_DIR", tmp_path / "archivo")
    wav = make_wav("Tema.wav", seconds=1.0)
    fila = {"path": str(wav), "name": wav.name, "verdict": "FAKE",
            "analyzed": True, "slsk_status": "", "codec": "WAV",
            "bitrate_kbps": 1411, "sample_rate": 44100, "duration_s": 1.0,
            "channels": 1, "bpm": None, "cutoff_hz": None, "detail": "",
            "freqs": None, "psd_db": None, "sr_used": None}
    iid = app.tree.insert("", "end", text=fila["name"],
                          values=app._row_values(fila))
    app.rows_by_iid[iid] = fila
    app.tree.selection_set(iid)
    monkeypatch.setattr(maceta.messagebox, "askyesno", lambda *a, **k: True)

    app.on_delete_selected()

    reg = maceta.read_audit(eventos={"borrado"})[0]
    assert reg["cancion"] == str(wav)
    assert reg["modo"] == "manual"
    assert not wav.exists(), "se archiva, no se borra de verdad"


def test_los_botones_de_sustituidas_dejan_rastro(app, make_wav,
                                                 monkeypatch):
    wav = make_wav("Tema.wav", seconds=1.0)
    fila = {"path": str(wav), "name": wav.name, "verdict": "FAKE",
            "analyzed": True, "slsk_status": "✓ sustituido (chroma)",
            "codec": "WAV", "bitrate_kbps": 1411, "sample_rate": 44100,
            "duration_s": 1.0, "channels": 1, "bpm": None,
            "cutoff_hz": None, "detail": "", "freqs": None,
            "psd_db": None, "sr_used": None}
    iid = app.tree.insert("", "end", text=fila["name"],
                          values=app._row_values(fila))
    app.rows_by_iid[iid] = fila
    maceta.index_mark_substituted(str(wav), "chroma")
    monkeypatch.setattr(maceta.messagebox, "askyesno", lambda *a, **k: True)

    app.on_unmark_substituted()

    reg = maceta.read_audit(eventos={"desmarcada"})[0]
    assert reg["cancion"] == str(wav)
    assert reg["modo"] == "manual"


def test_arrancar_y_cerrar_quedan_registrados(hacer_app):
    app = hacer_app()
    app._on_close()

    eventos = [r["ev"] for r in maceta.read_audit()]
    assert "arranque" in eventos
    assert "cierre" in eventos


# ---------- La vista de la pestaña Estadísticas ----------

def test_la_pestana_de_auditoria_existe(app):
    titulos = [app.stats_notebook.tab(i, "text")
               for i in range(app.stats_notebook.index("end"))]
    assert any("Auditoría" in t for t in titulos)
    assert any("Resumen" in t for t in titulos)


def test_la_tabla_se_llena_agrupada_por_dia(app):
    maceta.audit("descarga", cancion="/m/A.mp3", peer="pepe")
    maceta.audit("borrado", cancion="/m/B.mp3", modo="manual")

    # Solo lo que acabamos de hacer: abrir la app ya deja su «arranque»
    app._fill_audit_tree(maceta.read_audit(
        eventos={"descarga", "borrado"}))

    dias = app.audit_tree.get_children()
    assert len(dias) == 1, "los eventos de hoy van bajo un solo día"
    assert len(app.audit_tree.get_children(dias[0])) == 2
    resumen = app.audit_resumen_var.get()
    assert "2 eventos" in resumen
    assert "1 automáticos, 1 a mano" in resumen


def test_la_tabla_vacia_lo_dice_sin_romperse(app):
    app._fill_audit_tree([])
    assert "No hay nada registrado" in app.audit_resumen_var.get()


def test_el_historial_de_una_cancion_se_abre(app, make_wav):
    wav = make_wav("Tema.wav", seconds=1.0)
    maceta.audit("descarga", cancion=str(wav), peer="pepe")
    fila = {"path": str(wav), "name": wav.name, "verdict": "OK",
            "analyzed": True, "slsk_status": "", "codec": "WAV",
            "bitrate_kbps": 1411, "sample_rate": 44100, "duration_s": 1.0,
            "channels": 1, "bpm": None, "cutoff_hz": None, "detail": "",
            "freqs": None, "psd_db": None, "sr_used": None}
    iid = app.tree.insert("", "end", text=fila["name"],
                          values=app._row_values(fila))
    app.rows_by_iid[iid] = fila
    app.tree.selection_set(iid)

    app.on_song_history()
    app.update()

    historiales = [w for w in app.winfo_children()
                   if isinstance(w, maceta.AuditHistoryDialog)]
    assert historiales, "no se abrió el historial"
    assert len(historiales[0]._regs) == 1
    historiales[0].destroy()


def test_el_detalle_de_un_evento_se_abre(app):
    reg = {"ts": "2026-11-27T10:00:00", "ev": "sustitucion",
           "modo": "auto", "cancion": "/m/A.mp3", "nombre": "A.mp3",
           "detalle": "parecido 93%", "nueva": "/m/A.flac"}
    dlg = maceta.AuditDetailDialog(app, reg)
    app.update()
    assert dlg.winfo_exists()
    dlg.destroy()


def test_exportar_a_csv_escribe_las_columnas(app, tmp_path, monkeypatch):
    maceta.audit("descarga", cancion="/m/A.mp3", peer="pepe")
    app._fill_audit_tree(maceta.read_audit())
    destino = tmp_path / "auditoria.csv"
    monkeypatch.setattr(maceta.filedialog, "asksaveasfilename",
                        lambda *a, **k: str(destino))

    app.on_export_audit()

    contenido = destino.read_text(encoding="utf-8")
    assert "ts,ev,modo,nombre" in contenido
    assert "pepe" in contenido


@pytest.mark.parametrize("periodo", ["Hoy", "Últimos 7 días",
                                      "Últimos 30 días", "Todo"])
def test_cada_periodo_del_desplegable_funciona(app, periodo):
    maceta.audit("descarga", cancion="/m/A.mp3")
    app.audit_periodo_var.set(periodo)

    app.on_refresh_audit()
    app.update()

    assert app.winfo_exists()


def test_leer_el_registro_tras_cerrar_la_ventana_no_revienta(hacer_app):
    """El hilo que lee la auditoría puede terminar después de que cierres
    Maceta: Tk ya no acepta trabajo y eso no es un error."""
    app = hacer_app()
    app.destroy()

    app._audit_worker("", None, "")      # no debe lanzar


def test_una_descarga_que_no_se_puede_encolar_queda_registrada(app,
                                                               monkeypatch):
    """slskd devuelve 500 de vez en cuando con algún peer. Si no se
    audita, en el histórico parece que esa descarga nunca se intentó."""
    class ClienteRoto:
        def enqueue_download(self, *a, **k):
            raise RuntimeError("500 Server Error")

    respuesta = {"username": "Dancemaniako"}
    fichero = {"filename": r"C:\m\Tema.flac", "size": 1000}

    try:
        app._enqueue_pick(ClienteRoto(), None, respuesta, fichero,
                          "Artista - Tema", 7)
    except RuntimeError:
        pass        # el error sigue subiendo, como antes

    reg = maceta.read_audit(eventos={"error"})[0]
    assert reg["peer"] == "Dancemaniako"
    assert "500" in reg["detalle"]
