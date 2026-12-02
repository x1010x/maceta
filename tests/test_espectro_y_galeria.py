"""Lo que llegó estos días: detector de corte nuevo, galería de
espectros, histograma de cortes, columnas y limpieza de archivo/.

El detector es lo más delicado de todo el programa: de él sale el
veredicto de cada canción. Antes medía contra el pico del espectro —los
graves— y declaraba cortada a 15 kHz una canción con el muro clavado en
20 kHz. Estos tests fijan el comportamiento nuevo con muros de corte
conocido.
"""

import numpy as np
import pytest

import maceta


SR = 44100


def _senal(segundos=4.0, semilla=3):
    """Graves fuertes + agudos suaves: el caso que engañaba al detector."""
    rng = np.random.default_rng(semilla)
    t = np.arange(int(SR * segundos)) / SR
    return (1.0 * np.sin(2 * np.pi * 80 * t)
            + 0.5 * np.sin(2 * np.pi * 300 * t)
            + 0.15 * rng.standard_normal(len(t)))


def _con_muro(hz, **kw):
    """La misma señal recortada en seco a `hz`, como un encoder."""
    y = _senal(**kw)
    spec = np.fft.rfft(y)
    freqs = np.fft.rfftfreq(len(y), 1 / SR)
    spec[freqs > hz] = 0
    return np.fft.irfft(spec, n=len(y)).astype(np.float32)


def _corte(y):
    freqs, psd_db = maceta.compute_spectrum(y, SR)
    return maceta.find_cutoff(freqs, psd_db)


# ---------- El detector de corte ----------

@pytest.mark.parametrize("muro", [11000, 13000, 15000, 16000, 17500,
                                   19000, 20500])
def test_encuentra_el_muro_donde_esta(muro):
    assert abs(_corte(_con_muro(muro)) - muro) < 400


def test_no_se_lo_inventa_si_no_hay_muro():
    """Ruido hasta Nyquist: no hay corte que valga, y un transcode
    SIEMPRE deja muro, así que esto no es ningún fake."""
    corte = _corte(_senal().astype(np.float32))
    assert corte > 21000
    assert maceta.judge(320, corte, "MP3")[0] == "OK"


def test_un_rolloff_suave_no_se_confunde_con_un_corte():
    """El bug reportado: agudos que bajan poco a poco hasta el muro de
    los 20 kHz. Medido contra el pico daba 15 kHz → FAKE falso."""
    y = _senal()
    spec = np.fft.rfft(y)
    freqs = np.fft.rfftfreq(len(y), 1 / SR)
    spec *= np.clip(1 - (freqs - 10000) / 10000, 0, 1) ** 2
    spec[freqs > 20000] = 0
    corte = _corte(np.fft.irfft(spec, n=len(y)).astype(np.float32))
    assert corte > 17000, f"otra vez el falso FAKE: {corte:.0f} Hz"


def test_el_suavizado_respeta_los_bordes():
    """Con relleno de ceros, el último bin subía 80 dB y el corte salía
    siempre en Nyquist."""
    curva = np.full(500, -80.0)
    suave = maceta._suavizar(curva)
    assert abs(suave[0] + 80) < 0.001
    assert abs(suave[-1] + 80) < 0.001


def test_entre_dos_cortes_gana_el_mas_bajo_en_veredicto():
    bueno, malo = _corte(_con_muro(20500)), _corte(_con_muro(13000))
    assert maceta.judge(320, bueno, "MP3")[0] == "OK"
    assert maceta.judge(320, malo, "MP3")[0] == "FAKE"


# ---------- Curvas guardadas (la galería no decodifica dos veces) ----------

def test_la_curva_se_guarda_y_se_relee(make_wav):
    wav = make_wav("tema.wav", seconds=2.0)
    primera = maceta.spectrum_curve(str(wav))

    assert primera is not None
    assert maceta.curve_path(str(wav)).exists()

    # Lo guardado va diezmado a ~900 puntos: para dibujar sobra y pesa
    # unos KB en vez de decenas.
    guardada = maceta.load_spectrum_curve(str(wav))
    assert guardada is not None
    # El diezmado es por paso entero, así que queda cerca del
    # objetivo sin ser exacto (4097 -> 1025 con paso 4).
    assert 0 < len(guardada[0]) <= maceta.THUMB_PUNTOS * 2
    assert len(guardada[0]) < len(primera[0])
    assert guardada[0][-1] == pytest.approx(primera[0][-1], rel=0.01)


def test_analizar_deja_la_curva_lista(make_wav):
    """Analizar ya cuesta decodificar: la galería debe salir gratis."""
    wav = make_wav("tema.wav", seconds=2.0)
    fila = maceta.scan_row(str(wav))

    maceta.analyze_row(fila)

    assert maceta.load_spectrum_curve(str(wav)) is not None


def test_si_el_fichero_cambia_la_curva_tambien(make_wav):
    wav = make_wav("tema.wav", seconds=2.0)
    antes = maceta.curve_path(str(wav))
    wav.write_bytes(wav.read_bytes() + b"\x00" * 1000)   # otro tamaño

    assert maceta.curve_path(str(wav)) != antes


def test_una_curva_corrupta_no_rompe_nada(make_wav):
    wav = make_wav("tema.wav", seconds=2.0)
    maceta.spectrum_curve(str(wav))
    maceta.curve_path(str(wav)).write_bytes(b"esto no es un npz")

    assert maceta.load_spectrum_curve(str(wav)) is None
    assert not maceta.curve_path(str(wav)).exists(), "la borra al leerla"


def test_dibujar_una_miniatura_devuelve_un_png():
    freqs, psd = maceta.compute_spectrum(_con_muro(16000), SR)

    png = maceta.spectrum_png(freqs, psd, 16000, ancho=240, alto=92)

    assert png[:8] == b"\x89PNG\r\n\x1a\n"
    assert len(png) > 500


# ---------- Histograma de cortes ----------

def test_el_histograma_reparte_por_tramos():
    centros, cuentas = maceta.cutoff_histogram(
        [15100, 19900, 19910, 19950, 20100], paso=250)

    assert int(cuentas.sum()) == 5
    pico = centros[int(np.argmax(cuentas))]
    assert 19750 <= pico <= 20000


def test_el_histograma_aguanta_una_lista_vacia():
    _centros, cuentas = maceta.cutoff_histogram([])
    assert int(cuentas.sum()) == 0


def test_los_cortes_fuera_de_rango_no_se_pierden():
    _c, cuentas = maceta.cutoff_histogram([5000, 30000], paso=250)
    assert int(cuentas.sum()) == 2


# ---------- Cambiar el umbral no re-analiza ----------

def _fila(corte, codec="MP3"):
    return {"path": f"/m/{corte}.mp3", "name": f"{corte}.mp3",
            "codec": codec, "bitrate_kbps": 320, "sample_rate": 44100,
            "duration_s": 200.0, "channels": 2, "bpm": 120.0,
            "cutoff_hz": corte, "verdict": "", "detail": "",
            "analyzed": True, "slsk_status": "", "freqs": None,
            "psd_db": None, "sr_used": None}


def test_subir_el_umbral_cambia_veredictos_al_instante(app, monkeypatch):
    for corte in (15000, 19600, 20600):
        fila = _fila(corte)
        app.rows_by_iid[app.tree.insert(
            "", "end", text=fila["name"],
            values=app._row_values(fila))] = fila
    monkeypatch.setattr(maceta, "FAKE_CUTOFF_FLOOR_HZ", 16000)
    app._rejudge_all()
    assert sum(1 for r in app.rows_by_iid.values()
               if r["verdict"] == "FAKE") == 1

    monkeypatch.setattr(maceta, "FAKE_CUTOFF_FLOOR_HZ", 20000)
    cambiadas = app._rejudge_all()

    assert cambiadas == 1
    assert sum(1 for r in app.rows_by_iid.values()
               if r["verdict"] == "FAKE") == 2


def test_los_lossless_no_dependen_del_umbral(app, monkeypatch):
    fila = _fila(14000, codec="FLAC")
    app.rows_by_iid["I1"] = fila
    monkeypatch.setattr(maceta, "FAKE_CUTOFF_FLOOR_HZ", 21000)

    app._rejudge_all()

    assert fila["verdict"] == "LOSSLESS"


def test_el_histograma_ignora_los_lossless(app):
    app.rows_by_iid["I1"] = _fila(19000)
    app.rows_by_iid["I2"] = _fila(19000, codec="FLAC")

    assert app._cortes_de_la_biblioteca() == [19000]


# ---------- Columnas configurables ----------

def test_columnas_por_defecto_estan_todas(app):
    todas = list(app.tree.cget("columns"))
    visibles = app.columnas_visibles([], False, todas)
    assert "tec" not in visibles          # sin compacto, manda el trío
    assert {"codec", "bitrate", "sr"} <= set(visibles)


def test_compacto_quita_el_trio_redundante(app):
    todas = list(app.tree.cget("columns"))
    visibles = app.columnas_visibles([], True, todas)
    assert "tec" in visibles
    assert not {"codec", "bitrate", "sr"} & set(visibles)


def test_el_orden_elegido_manda(app):
    todas = list(app.tree.cget("columns"))
    visibles = app.columnas_visibles(["slsk", "verdict"], False, todas)
    assert visibles == ["slsk", "verdict"]


def test_una_columna_inventada_se_ignora(app):
    todas = list(app.tree.cget("columns"))
    assert app.columnas_visibles(["noexiste"], False, todas)


def test_cada_tabla_recuerda_sus_columnas(app):
    app.aplicar_columnas("results", ["name", "user"])

    assert list(app.results_tree.cget("displaycolumns")) == ["name", "user"]
    guardado = maceta.load_user_state()["column_order"]["results"]
    assert guardado == ["name", "user"]


def test_las_columnas_se_leen_de_las_cabeceras(app):
    nombres = {c: n for c, n, _v in app.columnas_de("results")}
    assert nombres["name"] == app.results_tree.heading("name", "text")


# ---------- Color de las carpetas ----------

@pytest.mark.parametrize("n,fake,pend,esperado", [
    (100, 5, 10, "hasfake"),      # hay FAKE: rojo, mande lo que mande
    (100, 0, 10, "clean"),        # sin FAKE y con algo analizado: verde
    (100, 0, 100, "pend"),        # nada analizado todavía: ámbar
    (0, 0, 0, ""),                # vacía
])
def test_el_color_de_una_carpeta(app, n, fake, pend, esperado):
    assert app.color_de_carpeta(n, fake, pend) == esperado


# ---------- Vaciar archivo/ ----------

def test_el_plan_separa_lo_que_ya_no_aporta(tmp_path, monkeypatch):
    musica = tmp_path / "Music" / "sub"
    musica.mkdir(parents=True)
    arch = tmp_path / "archivo"
    monkeypatch.setattr(maceta, "ARCHIVE_DIR", arch)
    destino = arch / str(musica).lstrip("/")
    destino.mkdir(parents=True)
    (destino / "Copia.1764500000.mp3").write_bytes(b"x" * 1000)
    (destino / "Ya La Tengo.mp3").write_bytes(b"y" * 2000)
    (musica / "Ya La Tengo.flac").write_bytes(b"w" * 10)

    plan = maceta.plan_purge_archive()

    assert plan["total"] == 2
    assert {p.name for p in plan["redundantes"]} == {
        "Copia.1764500000.mp3", "Ya La Tengo.mp3"}
    assert plan["bytes"]["redundantes"] == 3000


def test_sin_carpeta_archivo_el_plan_esta_vacio(tmp_path, monkeypatch):
    monkeypatch.setattr(maceta, "ARCHIVE_DIR", tmp_path / "no-existe")
    assert maceta.plan_purge_archive()["total"] == 0


def test_vaciar_manda_a_la_papelera_no_borra(tmp_path, monkeypatch):
    papelera = []
    monkeypatch.setattr(maceta, "to_trash",
                        lambda p: papelera.append(str(p)) or True)
    f = tmp_path / "x.mp3"
    f.write_bytes(b"z" * 500)

    n, liberado = maceta.purge_archive([f])

    assert (n, liberado) == (1, 500)
    assert papelera == [str(f)]
