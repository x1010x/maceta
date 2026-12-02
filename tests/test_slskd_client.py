"""El cliente de slskd, sin tocar la red.

Se sustituye `session.request` por una función de mentira: así se pueden
probar los casos que en real solo se ven con mala suerte (el 409 cuando
ya hay una búsqueda viva con el mismo texto, el corte de conexión que
tiene que reintentarse, un peer que no reporta bitrate…).
"""

import json

import pytest
import requests

import maceta


class RespuestaFalsa:
    def __init__(self, data=None, status=200):
        self._data = data if data is not None else {}
        self.status_code = status

    def raise_for_status(self):
        if self.status_code >= 400:
            err = requests.HTTPError(f"HTTP {self.status_code}")
            err.response = self
            raise err

    def json(self):
        return self._data


@pytest.fixture
def cliente(monkeypatch):
    """SlskdClient con un transporte falso.

    `cliente.llamadas` guarda (método, ruta, kwargs) de todo lo pedido y
    `cliente.responder` decide qué devolver.
    """
    c = maceta.SlskdClient("http://localhost:5030", "clave")
    c.llamadas = []
    c.responder = lambda metodo, ruta, kwargs: RespuestaFalsa({})

    def _request(metodo, url, **kwargs):
        ruta = url.replace("http://localhost:5030", "")
        c.llamadas.append((metodo, ruta, kwargs))
        return c.responder(metodo, ruta, kwargs)

    monkeypatch.setattr(c.session, "request", _request)
    monkeypatch.setattr(maceta.time, "sleep", lambda _s: None)
    return c


def test_manda_la_api_key_en_la_cabecera(cliente):
    assert cliente.session.headers["X-API-Key"] == "clave"


def test_ping_va_a_la_ruta_de_la_aplicacion(cliente):
    cliente.responder = lambda *a: RespuestaFalsa({"server": {"state": "Connected"}})
    info = cliente.ping()
    assert info["server"]["state"] == "Connected"
    assert cliente.llamadas[0][:2] == ("GET", "/api/v0/application")


def test_una_busqueda_manda_el_texto_y_el_timeout(cliente):
    cliente.responder = lambda *a: RespuestaFalsa({"id": "abc"})

    cliente.start_search("Artista - Tema", search_timeout_ms=30000)

    metodo, ruta, kwargs = cliente.llamadas[0]
    assert (metodo, ruta) == ("POST", "/api/v0/searches")
    assert kwargs["json"]["searchText"] == "Artista - Tema"
    assert kwargs["json"]["searchTimeout"] == 30000


def test_un_409_se_engancha_a_la_busqueda_que_ya_estaba(cliente):
    """slskd rechaza dos búsquedas vivas con el mismo texto. En vez de
    fallar, Maceta se engancha a la que ya hay."""
    viva = {"id": "la-de-antes", "searchText": "Artista - Tema",
            "state": "InProgress"}

    def _responder(metodo, ruta, kwargs):
        if metodo == "POST":
            return RespuestaFalsa({}, status=409)
        return RespuestaFalsa([viva])

    cliente.responder = _responder

    assert cliente.start_search("Artista - Tema")["id"] == "la-de-antes"


def test_un_409_sin_busqueda_viva_si_falla(cliente):
    def _responder(metodo, ruta, kwargs):
        if metodo == "POST":
            return RespuestaFalsa({}, status=409)
        return RespuestaFalsa([])

    cliente.responder = _responder

    with pytest.raises(requests.HTTPError):
        cliente.start_search("Artista - Tema")


def test_un_corte_de_conexion_se_reintenta(cliente):
    intentos = []

    def _responder(metodo, ruta, kwargs):
        intentos.append(ruta)
        if len(intentos) == 1:
            raise requests.ConnectionError("se cayó")
        return RespuestaFalsa({"ok": True})

    cliente.responder = _responder

    assert cliente.ping() == {"ok": True}
    assert len(intentos) == 2, "no reintentó tras el corte"


def test_si_no_hay_nadie_al_otro_lado_acaba_fallando(cliente):
    def _responder(*a):
        raise requests.ConnectionError("nadie")

    cliente.responder = _responder

    with pytest.raises(requests.ConnectionError):
        cliente.ping()
    assert len(cliente.llamadas) == maceta.HTTP_RETRIES


def test_encolar_una_descarga_manda_la_lista_de_ficheros(cliente):
    ficheros = [{"filename": r"C:\m\Tema.flac", "size": 30_000_000}]

    cliente.enqueue_download("pepe", ficheros)

    metodo, ruta, kwargs = cliente.llamadas[0]
    assert metodo == "POST"
    assert "pepe" in ruta
    enviado = kwargs.get("json") or json.loads(kwargs["data"])
    assert enviado[0]["filename"] == r"C:\m\Tema.flac"


def test_las_respuestas_de_una_busqueda_se_devuelven_tal_cual(cliente):
    datos = [{"username": "pepe", "files": [{"filename": "a.flac"}]}]
    cliente.responder = lambda *a: RespuestaFalsa(datos)

    assert cliente.get_responses("abc") == datos
    assert "abc" in cliente.llamadas[0][1]


def test_parar_una_busqueda_usa_su_id(cliente):
    cliente.stop_search("abc-123")
    assert "abc-123" in cliente.llamadas[0][1]


def test_la_url_base_no_duplica_la_barra(monkeypatch):
    c = maceta.SlskdClient("http://localhost:5030/", "k")
    assert c.base == "http://localhost:5030"
