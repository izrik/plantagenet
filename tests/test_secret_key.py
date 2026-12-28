"""Tests for the guard against running with the default secret key."""

import pytest

from plantagenet import Config, DEFAULT_SECRET_KEY, reject_default_secret_key


@pytest.fixture
def restore_config():
    key = Config.SECRET_KEY
    debug = Config.DEBUG
    yield
    Config.SECRET_KEY = key
    Config.DEBUG = debug


def test_refuses_to_serve_with_the_default_key(restore_config, capsys):
    Config.SECRET_KEY = DEFAULT_SECRET_KEY
    Config.DEBUG = False
    with pytest.raises(SystemExit) as excinfo:
        reject_default_secret_key()
    assert excinfo.value.code == 1
    assert 'PLANTAGENET_SECRET_KEY' in capsys.readouterr().err


def test_allows_a_generated_key(restore_config):
    Config.SECRET_KEY = '0f1e2d3c4b5a69788796a5b4c3d2e1f0' * 2
    Config.DEBUG = False
    reject_default_secret_key()


def test_allows_the_default_key_in_debug_mode(restore_config):
    Config.SECRET_KEY = DEFAULT_SECRET_KEY
    Config.DEBUG = True
    reject_default_secret_key()
