"""La ventana «🧪 Pasar los tests…» (Ayuda).

Sirve para que quien usa Maceta en su Mac pueda comprobar que la versión
que acaba de llegarle está sana ahí, no solo en el ordenador donde se
escribió. Aquí se prueba el parser de la salida de pytest y que la
ventana pinta el resultado — nunca se lanza pytest de verdad (sería un
pytest dentro de otro).
"""

import maceta


SALIDA = """============================= test session starts ==============================
collected 5 items

tests/test_analysis.py::test_judge_fake_low_cutoff PASSED                [ 20%]
tests/test_analysis.py::test_judge_ok PASSED                             [ 40%]
tests/test_buckets.py::test_row_bucket_fake FAILED                       [ 60%]
tests/test_buckets.py::test_row_bucket_ok PASSED                         [ 80%]
tests/test_config.py::test_colores SKIPPED (no hay tema)                 [100%]

=================================== FAILURES ===================================
/Users/x/maceta/tests/test_buckets.py:12: AssertionError
========================= 3 passed, 1 failed, 1 skipped ========================
"""


# ---------- Parser ----------

def test_cuenta_bien_lo_que_paso_y_lo_que_fallo():
    res = maceta.parse_pytest_output(SALIDA)
    assert res["pasados"] == 3
    assert res["fallados"] == 1
    assert res["saltados"] == 1
    assert res["total"] == 5


def test_agrupa_los_tests_por_fichero():
    res = maceta.parse_pytest_output(SALIDA)
    assert set(res["por_fichero"]) == {"tests/test_analysis.py",
                                       "tests/test_buckets.py",
                                       "tests/test_config.py"}
    assert ("test_row_bucket_fake", "FAILED") in \
        res["por_fichero"]["tests/test_buckets.py"]


def test_una_salida_vacia_no_rompe_nada():
    res = maceta.parse_pytest_output("")
    assert res["total"] == 0
    assert res["por_fichero"] == {}


def test_un_error_de_pytest_se_cuenta_como_fallo():
    res = maceta.parse_pytest_output(
        "tests/test_x.py::test_y ERROR                   [100%]\n")
    assert res["fallados"] == 1


def test_los_estados_conocidos_dicen_si_son_fallo():
    assert maceta.TEST_STATES["PASSED"][1] is False
    assert maceta.TEST_STATES["FAILED"][1] is True
    assert maceta.TEST_STATES["ERROR"][1] is True
    assert maceta.TEST_STATES["SKIPPED"][1] is False


# ---------- La ventana ----------

def test_la_ventana_se_abre_sin_lanzar_nada(app):
    dlg = maceta.TestsDialog(app, autorun=False)
    app.update()
    assert dlg.winfo_exists()
    assert not dlg.tree.get_children(), "no debería haber corrido nada"
    dlg.destroy()


def test_pinta_el_arbol_con_un_nodo_por_fichero(app, monkeypatch):
    monkeypatch.setattr(maceta.messagebox, "showerror", lambda *a, **k: None)
    dlg = maceta.TestsDialog(app, autorun=False)

    dlg._done(SALIDA, 12.0)
    app.update()

    ficheros = dlg.tree.get_children()
    assert len(ficheros) == 3
    textos = [dlg.tree.item(f, "text") for f in ficheros]
    assert "tests/test_buckets.py" in textos
    dlg.destroy()


def test_avisa_con_un_popup_cuando_todo_va_bien(app, monkeypatch):
    avisos = []
    monkeypatch.setattr(maceta.messagebox, "showinfo",
                        lambda t, m, *a, **k: avisos.append(m))
    dlg = maceta.TestsDialog(app, autorun=False)

    dlg._done("tests/test_x.py::test_y PASSED    [100%]\n", 3.0)
    app.update()

    assert avisos and "1 tests pasados" in avisos[0]
    assert maceta.VERSION in avisos[0]
    assert "✅" in dlg.estado_var.get()
    dlg.destroy()


def test_avisa_con_un_popup_cuando_algo_falla(app, monkeypatch):
    errores = []
    monkeypatch.setattr(maceta.messagebox, "showerror",
                        lambda t, m, *a, **k: errores.append(m))
    dlg = maceta.TestsDialog(app, autorun=False)

    dlg._done(SALIDA, 12.0)
    app.update()

    assert errores, "un fallo tiene que dar la cara"
    assert "test_row_bucket_fake" in errores[0]
    assert "❌" in dlg.estado_var.get()
    dlg.destroy()


def test_si_pytest_no_esta_lo_dice_en_vez_de_mentir(app, monkeypatch):
    avisado = []
    monkeypatch.setattr(maceta.messagebox, "showwarning",
                        lambda t, m, *a, **k: avisado.append(m))
    dlg = maceta.TestsDialog(app, autorun=False)

    dlg._done("No se encontró pytest en este entorno.", 0.1)
    app.update()

    assert avisado
    assert "salida completa" in dlg.estado_var.get()
    dlg.destroy()


def test_esta_en_el_menu_de_ayuda(app):
    barra = app.nametowidget(app.cget("menu"))
    etiquetas = []
    for i in range(barra.index("end") + 1):
        if barra.type(i) != "cascade":
            continue
        menu = barra.nametowidget(barra.entrycget(i, "menu"))
        for j in range(menu.index("end") + 1):
            if menu.type(j) not in ("separator", "tearoff"):
                etiquetas.append(menu.entrycget(j, "label"))
    assert any("Pasar los tests" in e for e in etiquetas)
