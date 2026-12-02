"""El aviso de «hay una versión nueva».

Cuando a alguien le copias un maceta.py nuevo encima (o lo baja la auto-
actualización), el proceso que está corriendo sigue siendo el viejo hasta
que se reinicia — y nadie se entera. Esto es lo que lo detecta y lo
avisa sin robar el foco.
"""

import tkinter as tk

import maceta


def _barras(app):
    """Las barras de aviso que hay colgando de la ventana."""
    return [w for w in app.winfo_children()
            if isinstance(w, tk.Frame) and str(w.cget("bg")) == "#1f6f3f"]


def _texto(barra):
    return " ".join(str(h.cget("text")) for h in barra.winfo_children()
                    if isinstance(h, tk.Label))


# ---------- Detección ----------

def test_lee_la_version_del_fichero_en_disco(app):
    assert app._version_on_disk() == maceta.VERSION


def test_no_avisa_si_no_ha_cambiado_nada(app, monkeypatch):
    monkeypatch.setattr(app, "_version_on_disk", lambda: maceta.VERSION)

    app._check_version_on_disk()
    app.update()

    assert not _barras(app)


def test_avisa_cuando_en_disco_hay_una_mas_nueva(app, monkeypatch):
    monkeypatch.setattr(app, "_version_on_disk", lambda: "99.0.0")

    app._check_version_on_disk()
    app.update()

    barras = _barras(app)
    assert len(barras) == 1
    assert "99.0.0" in _texto(barras[0])
    assert maceta.VERSION in _texto(barras[0])
    assert "99.0.0" in app.status.get()


def test_no_avisa_de_una_version_mas_vieja(app, monkeypatch):
    """Si por lo que sea en disco queda una anterior, callarse: avisar de
    «actualiza» para ir hacia atrás es peor que no decir nada."""
    monkeypatch.setattr(app, "_version_on_disk", lambda: "0.0.1")

    app._check_version_on_disk()
    app.update()

    assert not _barras(app)


def test_un_fichero_ilegible_no_rompe_el_aviso(app, monkeypatch):
    monkeypatch.setattr(app, "_version_on_disk", lambda: "")

    app._check_version_on_disk()
    app.update()

    assert not _barras(app)


def test_solo_avisa_una_vez_por_version(app, monkeypatch):
    monkeypatch.setattr(app, "_version_on_disk", lambda: "99.0.0")

    app._check_version_on_disk()
    app._check_version_on_disk()
    app._check_version_on_disk()
    app.update()

    assert len(_barras(app)) == 1


def test_una_version_aun_mas_nueva_vuelve_a_avisar(app, monkeypatch):
    monkeypatch.setattr(app, "_version_on_disk", lambda: "99.0.0")
    app._check_version_on_disk()
    monkeypatch.setattr(app, "_version_on_disk", lambda: "99.1.0")

    app._check_version_on_disk()
    app.update()

    barras = _barras(app)
    assert len(barras) == 1, "la barra vieja se reemplaza, no se apila"
    assert "99.1.0" in _texto(barras[0])


def test_el_aviso_se_puede_cerrar(app, monkeypatch):
    monkeypatch.setattr(app, "_version_on_disk", lambda: "99.0.0")
    app._check_version_on_disk()
    app.update()
    barra = _barras(app)[0]

    cerrar = [h for h in barra.winfo_children()
              if isinstance(h, tk.Label) and str(h.cget("text")) == "✕"][0]
    cerrar.event_generate("<Button-1>")
    app.update()

    assert not _barras(app)


def test_el_aviso_queda_en_la_auditoria(app, monkeypatch):
    monkeypatch.setattr(app, "_version_on_disk", lambda: "99.0.0")

    app._check_version_on_disk()

    reg = maceta.read_audit(eventos={"update"})[0]
    assert "99.0.0" in reg["detalle"]
    assert reg["modo"] == "auto"


# ---------- Reinicio ----------

def test_reiniciar_guarda_todo_antes_de_relanzar(app, monkeypatch,
                                                  tmp_path):
    musica = tmp_path / "MUSICA"
    musica.mkdir()
    app.folder.set(str(musica))
    app.search_tree.column("query", width=345)
    relanzado = []
    monkeypatch.setattr(maceta, "restart_self",
                        lambda: relanzado.append(True))
    monkeypatch.setattr(maceta.messagebox, "askyesno", lambda *a, **k: True)

    app.on_restart_for_update()

    assert relanzado, "no llegó a relanzarse"
    estado = maceta.load_user_state()
    assert estado["last_folder"] == str(musica)
    assert estado["column_widths"]["search_tree"]["query"] == 345


def test_si_dices_que_no_no_reinicia(app, monkeypatch):
    relanzado = []
    monkeypatch.setattr(maceta, "restart_self",
                        lambda: relanzado.append(True))
    monkeypatch.setattr(maceta.messagebox, "askyesno", lambda *a, **k: False)

    app.on_restart_for_update()

    assert not relanzado


def test_el_vigilante_se_programa_al_arrancar(app):
    assert app._version_avisada == maceta.VERSION
    assert app.VERSION_WATCH_MS >= 10_000, "no machacar el disco"
