"""El nodo «⬇ Descargas» del árbol de Biblioteca.

Lo que baja la Wishlist (y lo suelto que pidas) vive en downloads/ y
hasta ahora solo se veía en la pestaña Actividad. Ahora sale en el árbol
como una segunda raíz, debajo de la biblioteca: son canciones de verdad,
cuentan en los chips y se pueden analizar — pero no se mezclan con tu
música hasta que tú las mandes allí.
"""

import maceta


def _descarga(app, make_wav, nombre="Tema.wav", sub=""):
    """Crea un fichero dentro de DOWNLOADS_DIR y devuelve su ruta."""
    destino = maceta.DOWNLOADS_DIR / sub if sub else maceta.DOWNLOADS_DIR
    destino.mkdir(parents=True, exist_ok=True)
    wav = make_wav(nombre, seconds=1.0)
    final = destino / nombre
    wav.replace(final)
    return final


def _cargar(app):
    """Hace lo que hace el hilo, pero en el momento (tests sin esperas)."""
    app._download_rows_worker(app._wishlist_download_paths())
    app.update()


def _nodo_descargas(app):
    return [i for i in app.folder_tree.get_children("")
            if app.DOWNLOADS_LABEL in app.folder_tree.item(i, "text")][0]


def _filas_descarga(app):
    return {i: r for i, r in app.rows_by_iid.items()
            if r.get("es_descarga")}


# ---------- Carga ----------

def test_lo_descargado_entra_como_fila(app, make_wav):
    _descarga(app, make_wav, "Artista - Tema.wav")

    _cargar(app)

    filas = _filas_descarga(app)
    assert len(filas) == 1
    fila = next(iter(filas.values()))
    assert fila["name"] == "Artista - Tema.wav"
    assert fila["codec"]


def test_lo_que_esta_a_medio_bajar_no_entra(app, make_wav):
    _descarga(app, make_wav, "Entera.wav")
    _descarga(app, make_wav, "AMedias.wav", sub=".incomplete/pepe")

    _cargar(app)

    nombres = {r["name"] for r in _filas_descarga(app).values()}
    assert nombres == {"Entera.wav"}


def test_lo_que_no_es_audio_no_entra(app, make_wav):
    _descarga(app, make_wav, "Tema.wav")
    (maceta.DOWNLOADS_DIR / "notas.txt").write_text("hola", encoding="utf-8")

    _cargar(app)

    assert len(_filas_descarga(app)) == 1


def test_recargar_no_duplica_filas(app, make_wav):
    _descarga(app, make_wav, "Tema.wav")

    _cargar(app)
    _cargar(app)

    assert len(_filas_descarga(app)) == 1


def test_sin_carpeta_de_descargas_no_pasa_nada(app):
    app._load_download_rows()
    app.update()
    assert not _filas_descarga(app)


# ---------- El árbol ----------

def test_sale_una_segunda_raiz_de_descargas(app, make_wav, tmp_path):
    biblioteca = tmp_path / "MUSICA"
    biblioteca.mkdir()
    app.folder.set(str(biblioteca))
    _descarga(app, make_wav, "Tema.wav")
    _cargar(app)

    app._rebuild_folder_tree()
    app.update()

    raices = [app.folder_tree.item(i, "text")
              for i in app.folder_tree.get_children("")]
    assert any(app.DOWNLOADS_LABEL in t for t in raices), raices
    assert len(raices) == 2, "biblioteca arriba, descargas debajo"


def test_el_nodo_es_plano_sin_las_carpetas_de_slskd(app, make_wav,
                                                     tmp_path):
    """slskd crea una carpeta por descarga: el árbol se llenaba de ramas
    de un solo tema. Ahora cuelgan todas del nodo, sin carpetas."""
    biblioteca = tmp_path / "MUSICA"
    biblioteca.mkdir()
    app.folder.set(str(biblioteca))
    _descarga(app, make_wav, "Suelta.wav")
    _descarga(app, make_wav, "DePack.wav", sub="Album de pepe")
    _descarga(app, make_wav, "Otra.wav", sub="Beatport Top 100")
    _cargar(app)

    app._rebuild_folder_tree()
    app.update()

    nodo = _nodo_descargas(app)
    assert int(app.folder_tree.item(nodo, "values")[0]) == 3
    assert app.folder_tree.get_children(nodo) == ()


def test_las_de_la_wishlist_salen_en_su_propio_grupo(app, make_wav,
                                                     tmp_path):
    biblioteca = tmp_path / "MUSICA"
    biblioteca.mkdir()
    app.folder.set(str(biblioteca))
    dela = _descarga(app, make_wav, "DeWishlist.wav")
    _descarga(app, make_wav, "Suelta.wav")
    app.wishlist = [{"id": "w1", "artist": "A", "title": "B",
                     "status": "descargado", "path": str(dela)}]
    _cargar(app)

    app._rebuild_folder_tree()
    app.update()

    nodo = _nodo_descargas(app)
    hijos = [app.folder_tree.item(h, "text")
             for h in app.folder_tree.get_children(nodo)]
    assert hijos == ["🎧 De la Wishlist"]
    wiid = app.folder_tree.get_children(nodo)[0]
    assert int(app.folder_tree.item(wiid, "values")[0]) == 1


def test_el_grupo_de_wishlist_filtra_solo_las_suyas(app, make_wav,
                                                    tmp_path):
    dela = _descarga(app, make_wav, "DeWishlist.wav")
    _descarga(app, make_wav, "Suelta.wav")
    app.wishlist = [{"id": "w1", "artist": "A", "title": "B",
                     "status": "descargado", "path": str(dela)}]
    _cargar(app)

    app.folder_filter = app.WISHLIST_FILTER

    filas = _filas_descarga(app)
    visibles = [r for r in filas.values() if app._in_folder_filter(r)]
    assert len(visibles) == 1
    assert visibles[0]["name"] == "DeWishlist.wav"


def test_las_descargas_no_cuentan_en_la_carpeta_de_la_biblioteca(
        app, make_wav, tmp_path):
    biblioteca = tmp_path / "MUSICA"
    biblioteca.mkdir()
    app.folder.set(str(biblioteca))
    _descarga(app, make_wav, "Tema.wav")
    _cargar(app)

    stats = app._folder_stats()
    assert stats.get(str(biblioteca), [0])[0] == 0
    assert stats[str(maceta.DOWNLOADS_DIR)][0] == 1


def test_pinchar_el_nodo_filtra_solo_lo_descargado(app, make_wav, tmp_path):
    biblioteca = tmp_path / "MUSICA"
    biblioteca.mkdir()
    app.folder.set(str(biblioteca))
    _descarga(app, make_wav, "Tema.wav")
    _cargar(app)
    app._rebuild_folder_tree()
    nodo = _nodo_descargas(app)

    app.folder_tree.selection_set(nodo)
    app._on_folder_selected()
    app.update()

    assert app.folder_filter == str(maceta.DOWNLOADS_DIR)
    fila = next(iter(_filas_descarga(app).values()))
    assert app._in_folder_filter(fila)


# ---------- Contadores ----------

def test_una_descarga_fake_cuenta_en_el_chip_fake(app, make_wav):
    _descarga(app, make_wav, "Tema.wav")
    _cargar(app)
    fila = next(iter(_filas_descarga(app).values()))
    fila["verdict"] = "FAKE"
    fila["analyzed"] = True

    assert maceta.row_bucket(fila) == "fakes"


# ---------- Mandar a la biblioteca ----------

def test_mandar_a_la_biblioteca_mueve_el_fichero(app, make_wav, tmp_path,
                                                 monkeypatch):
    biblioteca = tmp_path / "MUSICA"
    biblioteca.mkdir()
    app.folder.set(str(biblioteca))
    origen = _descarga(app, make_wav, "Tema.wav")
    _cargar(app)
    iid = next(iter(_filas_descarga(app)))
    app.tree.selection_set(iid)
    monkeypatch.setattr(maceta.filedialog, "askdirectory",
                        lambda *a, **k: str(biblioteca))

    app.on_move_to_library()
    app.update()

    assert not origen.exists()
    assert (biblioteca / "Tema.wav").exists()
    assert not _filas_descarga(app), "ya no es una descarga"
    assert any(r["path"] == str(biblioteca / "Tema.wav")
               for r in app.rows_by_iid.values())


def test_mover_queda_auditado(app, make_wav, tmp_path, monkeypatch):
    biblioteca = tmp_path / "MUSICA"
    biblioteca.mkdir()
    origen = _descarga(app, make_wav, "Tema.wav")
    _cargar(app)
    app.tree.selection_set(next(iter(_filas_descarga(app))))
    monkeypatch.setattr(maceta.filedialog, "askdirectory",
                        lambda *a, **k: str(biblioteca))

    app.on_move_to_library()

    reg = maceta.read_audit(eventos={"movida"})[0]
    assert reg["cancion"] == str(origen)
    assert reg["modo"] == "manual"
    assert str(biblioteca) in reg["nueva"]


def test_no_machaca_un_fichero_que_ya_estaba(app, make_wav, tmp_path,
                                             monkeypatch):
    biblioteca = tmp_path / "MUSICA"
    biblioteca.mkdir()
    (biblioteca / "Tema.wav").write_bytes(b"el que ya tenia")
    _descarga(app, make_wav, "Tema.wav")
    _cargar(app)
    app.tree.selection_set(next(iter(_filas_descarga(app))))
    monkeypatch.setattr(maceta.filedialog, "askdirectory",
                        lambda *a, **k: str(biblioteca))

    app.on_move_to_library()

    assert (biblioteca / "Tema.wav").read_bytes() == b"el que ya tenia"
    assert len(list(biblioteca.glob("Tema*.wav"))) == 2


def test_cancelar_el_selector_no_mueve_nada(app, make_wav, monkeypatch):
    origen = _descarga(app, make_wav, "Tema.wav")
    _cargar(app)
    app.tree.selection_set(next(iter(_filas_descarga(app))))
    monkeypatch.setattr(maceta.filedialog, "askdirectory",
                        lambda *a, **k: "")

    app.on_move_to_library()

    assert origen.exists()


def test_sin_seleccionar_una_descarga_avisa(app, make_wav):
    _descarga(app, make_wav, "Tema.wav")
    _cargar(app)

    app.on_move_to_library()      # sin selección: solo un showinfo

    assert app.winfo_exists()


# ---------- Mover desde la pestaña Wishlist ----------

def test_mover_desde_wishlist_mueve_y_apunta_la_ruta_nueva(
        app, make_wav, tmp_path, monkeypatch):
    biblioteca = tmp_path / "MUSICA"
    biblioteca.mkdir()
    origen = _descarga(app, make_wav, "Tema.wav")
    app.wishlist = [{"id": "w1", "artist": "A", "title": "B",
                     "status": "descargado", "path": str(origen)}]
    app._refresh_wishlist_tree()
    app.wish_tree.selection_set("w1")
    monkeypatch.setattr(maceta.filedialog, "askdirectory",
                        lambda *a, **k: str(biblioteca))

    app.on_wish_move_to_library()
    app.update()

    assert (biblioteca / "Tema.wav").exists()
    assert not origen.exists()
    # El doble clic en la Wishlist tiene que seguir abriendo el tema
    assert app.wishlist[0]["path"] == str(biblioteca / "Tema.wav")


def test_mover_desde_wishlist_sin_descargar_avisa(app, monkeypatch):
    app.wishlist = [{"id": "w1", "artist": "A", "title": "B",
                     "status": "pendiente"}]
    app._refresh_wishlist_tree()
    app.wish_tree.selection_set("w1")

    app.on_wish_move_to_library()      # solo un showinfo

    assert app.winfo_exists()


def test_el_boton_de_mover_esta_en_las_dos_pestanas(app):
    etiquetas = []

    def _recoger(w):
        try:
            etiquetas.append(str(w.cget("text")))
        except Exception:
            pass
        for h in w.winfo_children():
            _recoger(h)

    _recoger(app)
    assert etiquetas.count("📥") >= 2, "falta el botón en Biblioteca o Wishlist"


# ---------- Por qué sigue ahí cada descarga ----------

def test_el_motivo_de_una_descarga_suelta(app):
    motivo = app.motivo_de_la_descarga("/d/Tema.flac", None, False)
    assert "suelta" in motivo and "manual" in motivo


def test_el_motivo_de_una_descarga_vinculada(app):
    link = {"original_name": "Artista - Tema.mp3",
            "original_path": "/m/Artista - Tema.mp3"}
    motivo = app.motivo_de_la_descarga("/d/Tema.flac", link, False)
    assert "Artista - Tema.mp3" in motivo
    assert "sin colocar" in motivo


def test_el_motivo_de_una_descartada(app):
    link = {"original_name": "Artista - Tema.mp3",
            "original_path": "/m/Artista - Tema.mp3"}
    motivo = app.motivo_de_la_descarga("/d/Tema.flac", link, True)
    assert motivo.startswith("🚫")


def test_la_fila_de_una_descarga_dice_por_que_esta_ahi(app, make_wav):
    _descarga(app, make_wav, "Tema.wav")

    _cargar(app)

    fila = next(iter(_filas_descarga(app).values()))
    assert "suelta" in fila["slsk_status"]
    assert fila["descartada"] is False


def test_una_descarga_descartada_se_marca_como_tal(app, make_wav,
                                                   tmp_path):
    ruta = _descarga(app, make_wav, "Tema.wav")
    original = tmp_path / "Artista - Tema.mp3"
    maceta.save_download_links({
        "tema.wav": {"original_path": str(original),
                     "original_name": original.name,
                     "original_folder": str(tmp_path),
                     "search_query": "q", "linked_at": "x"}})
    maceta.reject_candidate(str(original),
                            {"filename": "Tema.wav",
                             "size": ruta.stat().st_size}, "no coincide")

    _cargar(app)

    fila = next(iter(_filas_descarga(app).values()))
    assert fila["descartada"] is True
    assert "🚫" in fila["slsk_status"]


# ---------- Tirarlas ----------

def test_tirar_las_descartadas_a_la_papelera(app, make_wav, tmp_path,
                                             monkeypatch):
    ruta = _descarga(app, make_wav, "Mala.wav")
    _descarga(app, make_wav, "Buena.wav")
    original = tmp_path / "Artista - Tema.mp3"
    maceta.save_download_links({
        "mala.wav": {"original_path": str(original),
                     "original_name": original.name,
                     "original_folder": str(tmp_path),
                     "search_query": "q", "linked_at": "x"}})
    maceta.reject_candidate(str(original),
                            {"filename": "Mala.wav",
                             "size": ruta.stat().st_size}, "no coincide")
    _cargar(app)
    tiradas = []
    monkeypatch.setattr(maceta, "to_trash", lambda p: tiradas.append(str(p)))
    monkeypatch.setattr(maceta.messagebox, "askyesno", lambda *a, **k: True)

    app.on_trash_downloads(solo_descartadas=True)

    assert tiradas == [str(ruta)], "solo la descartada"
    assert len(_filas_descarga(app)) == 1
    assert maceta.read_audit(eventos={"borrado"})


def test_tirar_sin_confirmar_no_hace_nada(app, make_wav, monkeypatch):
    ruta = _descarga(app, make_wav, "Tema.wav")
    _cargar(app)
    app.tree.selection_set(next(iter(_filas_descarga(app))))
    monkeypatch.setattr(maceta.messagebox, "askyesno", lambda *a, **k: False)

    app.on_trash_downloads()

    assert ruta.exists()
