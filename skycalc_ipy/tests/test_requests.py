# -*- coding: utf-8 -*-
"""Offline tests for the HTTP handling in ``core``, against a local server.

The server stands in for the ESO skycalc server, so these tests exercise the
real niquests sessions (requests, retries, downloads) without network access.
"""

import io
import json
import logging
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

import numpy as np
import pytest
import niquests
from astropy.io import fits

from skycalc_ipy import core

TMPDIR = "abc123"


def _make_fits_bytes() -> bytes:
    hdul = fits.HDUList([
        fits.PrimaryHDU(),
        fits.BinTableHDU.from_columns([
            fits.Column(name="lam", format="D", array=np.arange(5.)),
        ]),
    ])
    buffer = io.BytesIO()
    hdul.writeto(buffer)
    return buffer.getvalue()


class FakeESO:
    """Configurable behaviour and request log of the fake server."""

    def __init__(self):
        self.post_delay = 0  # Seconds before responding to a POST
        self.post_status = 200
        self.post_body = json.dumps({"status": "success", "tmpdir": TMPDIR})
        self.fits_failures = 0  # Number of 503s before serving the FITS file
        self.deleter_body = "ok"
        self.requests = []  # (method, path) of every request received
        self.fits_bytes = _make_fits_bytes()

    def handle(self, handler):
        url = urlparse(handler.path)
        self.requests.append((handler.command, url.path))

        if handler.command == "POST":
            length = int(handler.headers.get("Content-Length", 0))
            handler.rfile.read(length)
            time.sleep(self.post_delay)
            return self.post_status, self.post_body.encode()

        if url.path == f"/tmp/{TMPDIR}/skytable.fits":
            if self.fits_failures > 0:
                self.fits_failures -= 1
                return 503, b""
            return 200, self.fits_bytes

        if url.path == "/api/rmtmp":
            assert parse_qs(url.query) == {"d": [TMPDIR]}
            return 200, self.deleter_body.encode()

        return 404, b""


@pytest.fixture
def fake_eso(monkeypatch, tmp_path):
    """Point core at a local fake ESO server and an empty cache dir."""
    state = FakeESO()

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def _respond(self):
            status, body = state.handle(self)
            try:
                self.send_response(status)
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            except ConnectionError:
                pass  # Client gave up waiting, see TestTimeout

        do_GET = do_POST = _respond

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever,
                              kwargs={"poll_interval": 0.01}, daemon=True)
    thread.start()

    monkeypatch.setattr(core.ESOQueryBase, "BASE_URL",
                        f"http://127.0.0.1:{server.server_port}")
    # No waiting between retries, to keep the tests fast.
    monkeypatch.setattr(niquests.RetryConfiguration, "get_backoff_time",
                        lambda self: 0)
    monkeypatch.setenv(core.CACHE_DIR_ENV, str(tmp_path))

    yield state

    server.shutdown()
    server.server_close()
    thread.join()


@pytest.fixture
def dead_server(monkeypatch):
    """Point core at a port where nothing listens, with no retries."""
    monkeypatch.setattr(core.ESOQueryBase, "BASE_URL", "http://127.0.0.1:1")
    monkeypatch.setattr(core.ESOQueryBase, "REQUEST_RETRIES", 0)


class TestSkyModelCall:
    def test_downloads_data_and_cleans_up(self, fake_eso, tmp_path):
        skymodel = core.SkyModel()
        skymodel(airmass=1.5)

        assert skymodel._last_status == "success"
        assert skymodel.data[0].header["DATE"] == "2017-01-07T00:00:00"
        assert list(skymodel.data[1].data["lam"]) == [0., 1., 2., 3., 4.]
        assert fake_eso.requests == [
            ("POST", "/api/skycalc"),
            ("GET", f"/tmp/{TMPDIR}/skytable.fits"),
            ("GET", "/api/rmtmp"),
        ]
        assert len(list(tmp_path.glob("skymodel_*.fits"))) == 1

    def test_second_call_is_served_from_cache(self, fake_eso, tmp_path):
        core.SkyModel()(airmass=1.5)
        n_requests = len(fake_eso.requests)

        skymodel = core.SkyModel()
        skymodel(airmass=1.5)
        assert len(fake_eso.requests) == n_requests
        assert skymodel.data[0].header["DATE"] == "2017-01-07T00:00:00"

        # A cache hit must release the file even if the table is read later.
        next(tmp_path.glob("skymodel_*.fits")).unlink()
        assert list(skymodel.data[1].data["lam"]) == [0., 1., 2., 3., 4.]

    def test_retries_fits_download(self, fake_eso):
        fake_eso.fits_failures = 2
        skymodel = core.SkyModel()
        skymodel()

        assert skymodel.data is not None
        downloads = [req for req in fake_eso.requests
                     if req[1].endswith("skytable.fits")]
        assert len(downloads) == 3

    def test_raises_when_fits_download_fails(self, fake_eso, caplog):
        fake_eso.fits_failures = core.SkyModel.REQUEST_RETRIES + 1
        with pytest.raises(niquests.HTTPError):
            core.SkyModel()()
        assert "Exception raised trying to get FITS data" in caplog.text

    def test_logs_validation_error(self, fake_eso, caplog):
        fake_eso.post_body = json.dumps(
            {"status": "fail", "tmpdir": "", "error": "airmass too big"})
        skymodel = core.SkyModel()
        skymodel()

        assert skymodel._last_status == "fail"
        assert skymodel.data is None
        assert fake_eso.requests == [("POST", "/api/skycalc")]
        assert "airmass too big" in caplog.text

    def test_raises_for_undecodable_response(self, fake_eso, caplog):
        fake_eso.post_body = "not json"
        with pytest.raises(ValueError):
            core.SkyModel()()
        assert "decode server response" in caplog.text

    def test_logs_failed_tmpdir_deletion(self, fake_eso, caplog):
        fake_eso.deleter_body = "nope"
        skymodel = core.SkyModel()
        skymodel()

        assert skymodel.data is not None
        assert "Could not delete server tmpdir" in caplog.text


class TestDeleteServerTmpdir:
    def test_logs_connection_error(self, dead_server, caplog):
        skymodel = core.SkyModel()
        with skymodel._new_session() as session:
            skymodel._delete_server_tmpdir(session, TMPDIR)
        assert "trying to delete tmp dir" in caplog.text


class TestSendRequest:
    def test_post_is_not_retried_on_server_error(self, fake_eso, caplog):
        fake_eso.post_status = 503
        with pytest.raises(niquests.HTTPError) as excinfo:
            core.SkyModel()._send_request()

        assert excinfo.value.response.status_code == 503
        assert fake_eso.requests == [("POST", "/api/skycalc")]
        assert "Error response 503" in caplog.text

    def test_raises_on_connection_error(self, dead_server, caplog):
        with pytest.raises(niquests.ConnectionError):
            core.SkyModel()._send_request()
        assert "An error occurred while requesting" in caplog.text


class TestTimeout:
    def test_slow_response_is_not_limited_by_connect_timeout(
            self, fake_eso, monkeypatch):
        monkeypatch.setattr(core.ESOQueryBase, "REQUEST_TIMEOUT", (0.2, 10))
        fake_eso.post_delay = 0.5
        skymodel = core.SkyModel()
        skymodel()
        assert skymodel.data is not None

    def test_raises_if_response_takes_too_long(self, fake_eso, monkeypatch):
        monkeypatch.setattr(core.ESOQueryBase, "REQUEST_TIMEOUT", (10, 0.2))
        fake_eso.post_delay = 0.5
        with pytest.raises(niquests.ReadTimeout):
            core.SkyModel()()


class TestAlmanacQueryCall:
    def test_returns_almanac_data(self, fake_eso):
        fake_eso.post_body = json.dumps(
            {"output": {"target": {"target_airmass": 1.25}}})
        params = {"ra": 11., "dec": 22., "date": "1999-01-02T02:03:04"}

        data = core.AlmanacQuery(params)()

        assert data["airmass"] == 1.25
        assert core.AlmanacQuery(params)() == data
        assert fake_eso.requests == [("POST", "/api//skycalc_almanac")]


@pytest.fixture(autouse=True)
def _capture_core_logs(caplog):
    caplog.set_level(logging.INFO, logger=core.logger.name)
