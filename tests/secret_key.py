import pytest

import plantagenet
from plantagenet import Config


def test_check_secret_key_refuses_the_default(monkeypatch):
    monkeypatch.setattr(Config, 'SECRET_KEY', 'secret')
    monkeypatch.setattr(Config, 'DEBUG', False)

    with pytest.raises(SystemExit) as excinfo:
        plantagenet.check_secret_key()

    assert excinfo.value.code == 1


def test_check_secret_key_warns_in_debug(monkeypatch, capsys):
    monkeypatch.setattr(Config, 'SECRET_KEY', 'secret')
    monkeypatch.setattr(Config, 'DEBUG', True)

    plantagenet.check_secret_key()

    assert 'built-in default' in capsys.readouterr().err


def test_check_secret_key_accepts_a_custom_key(monkeypatch, capsys):
    monkeypatch.setattr(Config, 'SECRET_KEY', 'a-generated-key')
    monkeypatch.setattr(Config, 'DEBUG', False)

    plantagenet.check_secret_key()

    assert capsys.readouterr().err == ''
