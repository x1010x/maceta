"""Lo que se descarta no se vuelve a bajar.

Reportado a mano: «te bajas una y luego no la queremos porque no es la
misma, pero luego vuelve a bajarse la misma». Pasaba porque el descarte
vivía solo en memoria (`plan["tried"]`) y la siguiente búsqueda volvía a
elegir exactamente el mismo fichero.
"""

import json

import maceta


def _fichero(nombre="Artista - Tema.flac", mb=30, br=1000, length=200):
    return {"filename": rf"C:\music\{nombre}", "size": int(mb * 1024 * 1024),
            "bitRate": br, "extension": nombre.rsplit(".", 1)[-1],
            "length": length}


def _respuestas(*ficheros, usuario="pepe"):
    return [{"username": usuario, "hasFreeUploadSlot": True,
             "uploadSpeed": 900000, "queueLength": 0,
             "files": list(ficheros)}]


# ---------- La firma ----------

def test_la_firma_no_depende_del_peer():
    f1 = {"filename": r"C:\a\Tema.flac", "size": 30_000_000}
    f2 = {"filename": "/home/otro/Tema.flac", "size": 30_000_000}
    assert maceta.candidate_sig(f1) == maceta.candidate_sig(f2)


def test_dos_ficheros_distintos_tienen_firmas_distintas():
    assert maceta.candidate_sig(_fichero("A.flac")) != \
        maceta.candidate_sig(_fichero("B.flac"))


def test_un_tamano_parecido_cuenta_como_el_mismo_fichero():
    """Los peers reportan tamaños con pequeñas diferencias; se redondea
    a 64 KB para que no se cuele el mismo fichero dos veces."""
    a = {"filename": "Tema.flac", "size": 30_000_000}
    b = {"filename": "Tema.flac", "size": 30_000_100}
    assert maceta.candidate_sig(a) == maceta.candidate_sig(b)


def test_la_clave_de_cancion_sobrevive_al_cambio_de_formato():
    assert maceta.reject_key("/m/Artista - Tema.mp3") == \
        maceta.reject_key("/otra/carpeta/Artista - Tema.flac")


# ---------- Guardar y recordar ----------

def test_un_descarte_se_guarda_en_disco():
    maceta.reject_candidate("/m/Tema.mp3", _fichero(), "no coincide")

    guardado = json.loads(maceta.REJECTS_PATH.read_text(encoding="utf-8"))
    assert guardado["tema"] == [maceta.candidate_sig(_fichero())]


def test_el_descarte_sobrevive_al_reinicio(monkeypatch):
    maceta.reject_candidate("/m/Tema.mp3", _fichero(), "no coincide")
    monkeypatch.setattr(maceta, "_rejects_cache", None)   # como al arrancar

    assert maceta.candidate_sig(_fichero()) in \
        maceta.rejects_for("/m/Tema.mp3")


def test_descartar_dos_veces_no_duplica():
    maceta.reject_candidate("/m/Tema.mp3", _fichero(), "x")
    maceta.reject_candidate("/m/Tema.mp3", _fichero(), "x")

    assert len(maceta.rejects_for("/m/Tema.mp3")) == 1


def test_los_descartes_son_por_cancion():
    maceta.reject_candidate("/m/Uno.mp3", _fichero(), "x")

    assert maceta.rejects_for("/m/Dos.mp3") == set()


def test_no_crece_sin_fin():
    for i in range(maceta.MAX_REJECTS_POR_CANCION + 20):
        maceta.reject_candidate("/m/Tema.mp3", _fichero(f"v{i}.flac"), "x")

    assert len(maceta.rejects_for("/m/Tema.mp3")) == \
        maceta.MAX_REJECTS_POR_CANCION


def test_olvidar_los_descartes_de_una_cancion():
    maceta.reject_candidate("/m/Uno.mp3", _fichero(), "x")
    maceta.reject_candidate("/m/Dos.mp3", _fichero(), "x")

    assert maceta.forget_rejects("/m/Uno.mp3") == 1

    assert maceta.rejects_for("/m/Uno.mp3") == set()
    assert maceta.rejects_for("/m/Dos.mp3"), "la otra no se toca"


def test_olvidarlos_todos():
    maceta.reject_candidate("/m/Uno.mp3", _fichero("a.flac"), "x")
    maceta.reject_candidate("/m/Dos.mp3", _fichero("b.flac"), "x")

    assert maceta.forget_rejects() == 2
    assert maceta.rejects_for("/m/Uno.mp3") == set()


def test_un_fichero_de_descartes_corrupto_no_rompe(monkeypatch):
    maceta.REJECTS_PATH.write_text("{roto", encoding="utf-8")
    monkeypatch.setattr(maceta, "_rejects_cache", None)

    assert maceta.rejects_for("/m/Tema.mp3") == set()


# ---------- Elegir salta lo descartado ----------

def test_no_se_vuelve_a_elegir_lo_descartado():
    malo = _fichero("Artista - Tema (directo).flac", mb=40)
    bueno = _fichero("Artista - Tema.flac", mb=30)
    respuestas = _respuestas(malo, bueno)

    primero = maceta.choose_best(respuestas, "Artista - Tema")[1]
    excluir = {maceta.candidate_sig(primero)}
    segundo = maceta.choose_best(respuestas, "Artista - Tema",
                                 excluir=excluir)[1]

    assert segundo["filename"] != primero["filename"]


def test_si_todo_esta_descartado_no_hay_candidata():
    f = _fichero()
    respuestas = _respuestas(f)

    assert maceta.choose_best(respuestas, "Artista - Tema",
                              excluir={maceta.candidate_sig(f)}) is None


def test_el_mismo_fichero_de_otro_peer_tambien_se_salta():
    """Es el caso que más molestaba: la misma versión servida por otro
    usuario volvía a colarse."""
    f = _fichero()
    respuestas = (_respuestas(f, usuario="pepe")
                  + _respuestas(dict(f), usuario="juan"))

    assert maceta.choose_best(respuestas, "Artista - Tema",
                              excluir={maceta.candidate_sig(f)}) is None


def test_la_escalada_tampoco_las_ofrece():
    malo, bueno = _fichero("A.flac"), _fichero("B.flac")
    respuestas = _respuestas(malo, bueno)

    ranked = maceta.ranked_candidates(
        respuestas, "Artista - Tema",
        excluir={maceta.candidate_sig(malo)})

    assert [f["filename"] for _r, f in ranked] == [bueno["filename"]]


# ---------- Integración con la app ----------

def _fila(tmp_path):
    ruta = tmp_path / "Artista - Tema.mp3"
    ruta.write_bytes(b"x" * 1000)
    return {"path": str(ruta), "name": ruta.name, "verdict": "FAKE",
            "analyzed": True, "slsk_status": "", "codec": "MP3",
            "bitrate_kbps": 320, "sample_rate": 44100, "duration_s": 200.0,
            "channels": 2, "bpm": None, "cutoff_hz": None, "detail": "",
            "freqs": None, "psd_db": None, "sr_used": None}


def test_una_descarga_que_no_coincide_queda_descartada(app, tmp_path,
                                                       make_wav):
    fila = _fila(tmp_path)
    bajada = make_wav("descarga.wav", seconds=1.0)

    app._descartar_descarga(fila, str(bajada), "no coincide (duración)")

    assert maceta.rejects_for(fila["path"])
    reg = maceta.read_audit(eventos={"descartada"})[0]
    assert reg["cancion"] == fila["path"]
    assert "no coincide" in reg["detalle"]


def test_olvidar_descartes_desde_la_biblioteca(app, tmp_path, make_wav):
    fila = _fila(tmp_path)
    bajada = make_wav("descarga.wav", seconds=1.0)
    app._descartar_descarga(fila, str(bajada), "mala")
    iid = app.tree.insert("", "end", text=fila["name"],
                          values=app._row_values(fila))
    app.rows_by_iid[iid] = fila
    app.tree.selection_set(iid)

    app.on_forget_rejects()

    assert maceta.rejects_for(fila["path"]) == set()
    assert "vuelven a estar disponibles" in app.status.get()


def test_descartar_sin_fila_no_revienta(app, make_wav):
    bajada = make_wav("descarga.wav", seconds=1.0)
    app._descartar_descarga(None, str(bajada), "x")
    app._descartar_descarga({}, str(bajada), "x")
    assert app.winfo_exists()
