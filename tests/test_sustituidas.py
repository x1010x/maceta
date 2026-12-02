"""El chip «Sustituidas» y los dos botones que lo vacían.

Verde (✅ on_mark_verified): las que quedaron bien → Listas.
Rojo  (❌ on_unmark_substituted): las que siguen siendo FAKE → vuelven a
FAKE para rebuscarlas. Ninguno de los dos toca ficheros.
"""

import pytest

import maceta


def _fila(ruta, verdict="FAKE", sub=True):
    return {
        "path": str(ruta), "name": ruta.name, "codec": "MP3",
        "bitrate_kbps": 320, "sample_rate": 44100, "duration_s": 200.0,
        "channels": 2, "bpm": 120.0, "cutoff_hz": 14282,
        "verdict": verdict, "detail": "Corte 14282 Hz",
        "freqs": None, "psd_db": None, "sr_used": 44100,
        "analyzed": True,
        "slsk_status": "✓ sustituido (chroma)" if sub else "",
    }


def _meter(app, ruta, **kw):
    fila = _fila(ruta, **kw)
    iid = app.tree.insert("", "end", text=fila["name"],
                          values=app._row_values(fila))
    app.rows_by_iid[iid] = fila
    return iid, fila


# ---------- Clasificación ----------

def test_una_sustituida_va_al_chip_de_sustituidas(tmp_path):
    assert maceta.row_bucket(_fila(tmp_path / "x.mp3")) == "sustituidas"


def test_sin_la_marca_vuelve_a_su_veredicto(tmp_path):
    assert maceta.row_bucket(
        _fila(tmp_path / "x.mp3", sub=False)) == "fakes"
    assert maceta.row_bucket(
        _fila(tmp_path / "x.mp3", verdict="OK", sub=False)) == "listas"


# ---------- Marca persistente ----------

def test_la_marca_de_sustituida_sobrevive_al_indice(make_wav):
    wav = make_wav("cancion.wav", seconds=1.0)
    maceta.index_mark_substituted(str(wav), "chroma")
    assert maceta.index_substituted(str(wav))


def test_quitar_la_marca_la_borra_del_indice(make_wav):
    wav = make_wav("cancion.wav", seconds=1.0)
    maceta.index_mark_substituted(str(wav), "chroma")

    assert maceta.index_unmark_substituted(str(wav)) is True

    assert not maceta.index_substituted(str(wav))
    # Y quitarla otra vez no miente diciendo que hizo algo
    assert maceta.index_unmark_substituted(str(wav)) is False


def test_quitar_la_marca_no_borra_el_fichero(make_wav):
    wav = make_wav("cancion.wav", seconds=1.0)
    maceta.index_mark_substituted(str(wav), "chroma")
    maceta.index_unmark_substituted(str(wav))
    assert wav.exists()


def test_dar_por_buena_pisa_la_marca_de_sustituida(make_wav):
    wav = make_wav("cancion.wav", seconds=1.0)
    maceta.index_mark_substituted(str(wav), "chroma")
    maceta.index_mark_ready(str(wav))
    assert maceta.index_ready(str(wav))
    assert not maceta.index_substituted(str(wav))


# ---------- Los botones ----------

def test_el_boton_rojo_saca_las_fakes_de_sustituidas(app, make_wav,
                                                     monkeypatch):
    mala = make_wav("mala.wav", seconds=1.0)
    buena = make_wav("buena.wav", seconds=1.0)
    iid_mala, fila_mala = _meter(app, mala, verdict="FAKE")
    iid_buena, fila_buena = _meter(app, buena, verdict="OK")
    maceta.index_mark_substituted(str(mala), "chroma")
    monkeypatch.setattr(maceta.messagebox, "askyesno", lambda *a, **k: True)

    app.on_unmark_substituted()

    assert maceta.row_bucket(fila_mala) == "fakes"
    assert not maceta.index_substituted(str(mala))
    # La que estaba bien no se toca: esa es para el botón verde
    assert maceta.row_bucket(fila_buena) == "sustituidas"


def test_el_boton_rojo_respeta_la_seleccion(app, make_wav, monkeypatch):
    buena = make_wav("buena.wav", seconds=1.0)
    iid, fila = _meter(app, buena, verdict="OK")
    app.tree.selection_set(iid)
    monkeypatch.setattr(maceta.messagebox, "askyesno", lambda *a, **k: True)

    app.on_unmark_substituted()

    assert maceta.row_bucket(fila) == "listas"


def test_el_boton_rojo_no_hace_nada_si_dices_que_no(app, make_wav,
                                                    monkeypatch):
    mala = make_wav("mala.wav", seconds=1.0)
    _iid, fila = _meter(app, mala, verdict="FAKE")
    maceta.index_mark_substituted(str(mala), "chroma")
    monkeypatch.setattr(maceta.messagebox, "askyesno", lambda *a, **k: False)

    app.on_unmark_substituted()

    assert maceta.row_bucket(fila) == "sustituidas"
    assert maceta.index_substituted(str(mala))


def test_el_boton_verde_manda_las_buenas_a_listas(app, make_wav,
                                                  monkeypatch):
    buena = make_wav("buena.wav", seconds=1.0)
    _iid, fila = _meter(app, buena, verdict="OK")
    maceta.index_mark_substituted(str(buena), "chroma")
    monkeypatch.setattr(maceta.messagebox, "askyesno", lambda *a, **k: True)

    app.on_mark_verified()

    assert maceta.row_bucket(fila) == "listas"
    assert maceta.index_ready(str(buena))


@pytest.mark.parametrize("metodo", ["on_mark_verified",
                                    "on_unmark_substituted"])
def test_sin_candidatas_avisa_y_no_revienta(app, metodo):
    getattr(app, metodo)()      # tabla vacía: solo un showinfo
    assert app.winfo_exists()


def test_los_dos_botones_estan_en_la_barra(app):
    """El rojo nació porque el usuario no tenía forma de sacar de
    Sustituidas lo que seguía en rojo."""
    etiquetas = []

    def _recoger(w):
        try:
            etiquetas.append(str(w.cget("text")))
        except Exception:
            pass
        for h in w.winfo_children():
            _recoger(h)

    _recoger(app)
    assert "✅" in etiquetas, "falta el botón de dar por buenas"
    assert "❌" in etiquetas, "falta el botón de sacar de Sustituidas"
