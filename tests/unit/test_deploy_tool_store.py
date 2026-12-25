from pathlib import Path
from unittest.mock import MagicMock, create_autospec

import pytest
from ftp_account_readers import read_deploy_tool

from ftp_sync.models import AppKind, FtpProtocol
from ftp_sync.stores.deploy_tool_store import DeployToolStore
from tests.conftest import make_account


@pytest.fixture
def tool(tmp_path: Path) -> Path:
    path = tmp_path / "deploy-tool"
    path.mkdir()
    (path / "export_ftp.php").write_text("<?php", encoding="utf-8")
    return path


@pytest.fixture
def config(tmp_path: Path) -> Path:
    path = tmp_path / "config_animate-web.php"
    path.write_text("<?php", encoding="utf-8")
    return path


@pytest.fixture
def reader(monkeypatch: pytest.MonkeyPatch) -> MagicMock:
    mock: MagicMock = create_autospec(read_deploy_tool, return_value=[make_account(name="Web")])
    monkeypatch.setattr("ftp_sync.stores.deploy_tool_store.read_deploy_tool", mock)
    return mock


def test_load_returns_the_accounts_of_the_library_reader(
    reader: MagicMock, tool: Path, config: Path
) -> None:
    assert DeployToolStore(tool, config).load() == [make_account(name="Web")]
    reader.assert_called_once_with(tool, config)


def test_asks_for_the_config_path_until_it_exists(
    monkeypatch: pytest.MonkeyPatch, reader: MagicMock, tool: Path, config: Path
) -> None:
    answers = iter(["  D:/does/not/exist.php", f' "{config}" '])
    monkeypatch.setattr("ftp_sync.menu.ask_text", lambda _prompt: next(answers))

    DeployToolStore(tool).load()

    reader.assert_called_once_with(tool, config)


def test_available_only_with_export_script(tmp_path: Path, tool: Path) -> None:
    assert DeployToolStore(tool).is_available()
    assert not DeployToolStore(tmp_path).is_available()
    assert not DeployToolStore(None).is_available()


def test_source_only_contract(tool: Path) -> None:
    store = DeployToolStore(tool)
    assert store.kind is AppKind.DEPLOY_TOOL and not store.kind.is_writable
    assert not store.supports(FtpProtocol.FTP)
    with pytest.raises(NotImplementedError):
        store.add(make_account())
