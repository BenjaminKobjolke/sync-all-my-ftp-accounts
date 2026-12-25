"""FTP logins of one deploy-tool config file. Source only: accounts are never written here.

The shared account reader library runs the deploy tool's export script and maps its output.
"""

from pathlib import Path

from ftp_account_readers import is_deploy_tool_available, read_deploy_tool

from ftp_sync import constants, menu
from ftp_sync.app_logger import AppLogger
from ftp_sync.models import AppKind, FtpAccount, FtpProtocol


class DeployToolStore:
    kind = AppKind.DEPLOY_TOOL

    def __init__(self, tool_path: Path | None, config_path: Path | None = None) -> None:
        """`config_path` None = ask for it when loading (interactive runs)."""
        self._tool_path = tool_path
        self._config_path = config_path

    def is_available(self) -> bool:
        return is_deploy_tool_available(self._tool_path)

    def load(self) -> list[FtpAccount]:
        assert self._tool_path is not None  # SyncRunner only loads available stores
        config = self._config_path or _ask_config_path()
        # The export runs inside the deploy tool's folder, where a relative path would not be found.
        return read_deploy_tool(self._tool_path, config.resolve())

    def add(self, account: FtpAccount) -> None:
        raise NotImplementedError(f"{self.kind.label} is a source only")

    def supports(self, protocol: FtpProtocol) -> bool:
        return False


def _ask_config_path() -> Path:
    while True:
        # Explorer's "Copy as path" wraps the path in quotes.
        path = Path(menu.ask_text(constants.DEPLOY_CONFIG_PROMPT).strip().strip('"'))
        if path.is_file():
            return path
        AppLogger.warning(f"File not found: {path}")
