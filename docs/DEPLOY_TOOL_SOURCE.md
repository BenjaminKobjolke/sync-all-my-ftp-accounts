# Deploy Tool Config as Sync Source

Reads the FTP logins of **one** deploy-tool config file (`config_*.php`, e.g.
`D:\wamp64\www\animate-web-interface\deploy\config_animate-web.php`) and creates them in
WinSCP, FileZilla, Notepad++ NppFTP and fman. The deploy tool is a **source only**; nothing
is ever written to it.

The config is not parsed in Python. The deploy tool reads it with its own
`XDDeploy\Config` classes through `export_ftp.php`, so presets, defaults (`transferType` FTP,
port 0 = protocol default) and validation are exactly those of a real deploy.

The shared library `python-ftp-account-readers` runs the export script and maps its JSON
(`read_deploy_tool`, `is_deploy_tool_available`). This repo keeps the path prompt, the
`--deploy-config` option, the settings key and the source-only store.

## Setup

1. The deploy tool must contain `export_ftp.php` and its bundled `php\php.exe`.
2. Add its folder to `settings.json` (gitignored; see `settings.example.json`):

   ```json
   {
     "deploy_tool_path": "D:/wamp64/www/deploy-tool"
   }
   ```

   - Missing key, or no `export_ftp.php` there → **Deploy tool config** is not offered.
   - Present but not a non-empty string → the run stops with an error.
   - Other settings location: `FTP_SYNC_SETTINGS_PATH`.

## Usage

```bat
start.bat
:: pick "Deploy tool config", then enter the config path when asked:
:: Deploy config file: "D:\wamp64\www\animate-web-interface\deploy\config_animate-web.php"

start.bat --source deploytool --deploy-config D:\path\to\deploy\config_site.php
start.bat --source deploytool --deploy-config ..\my-project\deploy\config_site.php
```

The prompt accepts the surrounding quotes from Explorer's "Copy as path" and asks again
while the file does not exist.

The option and the prompt both accept a relative path. It is based on the current folder of the
sync process, not on the deploy tool's folder. `start.bat` switches to the folder of this
project first, so with it the path starts there, wherever you call it from.

## Imported accounts

`export_ftp.php` prints one JSON entry per config in the file:

| Field | Value |
|---|---|
| name | `name` of the config entry |
| folder | none — created at top level |
| host / user / password | `ftp.server` / `ftp.username` / `ftp.password` |
| protocol | `ftp.transferType` (`FTP`, `FTPS`, `SFTP`; default FTP) |
| port | `ftp.port`, or the protocol default (21 / 22) when 0 or missing |
| remote dir | `ftp.root` without trailing `/` (`/` → none) |

A file with two entries (e.g. `/` and `/vendor`) on the same host + user yields two accounts;
the second is reported `found` once the first was created (matching ignores the remote dir).

An invalid config (e.g. an empty `*_example.php`) makes the deploy tool print its validation
errors without a JSON line; the run stops and shows that output. The run also stops when the
export takes longer than 30 seconds.

SFTP configs with a `keyFile` and an empty password get the usual password prompt
(enter existing / leave empty) before creation.

## Deploy-tool side

| File | Role |
|---|---|
| `export_ftp.php` | CLI: same bootstrap as `deploy.php` (+ `Translations::setPath`), prints the JSON line; missing file → exit 1 |
| `XDDeploy/Config/Manager.php` | `getConfigsFromFile($file)` — load a config from any path; shared `createConfigs()` also used by `getConfigByIndex` / `getConfigByName` |
| `XDDeploy/Config/FtpExport.php` | `toJson(Config[])` — serializes the resolved `Ftp` getters |
| `Tests/offline/ftp_export_tests.php` | Offline tests: defaults, single config, invalid config (`php Tests/offline/run.php`) |

## Implementation (this repo)

| File | Role |
|---|---|
| `src/ftp_sync/config/deploy_tool.py` | `load_deploy_tool_path(path)` |
| `src/ftp_sync/config/settings.py` | `Settings.deploy_tool_path` |
| `src/ftp_sync/stores/deploy_tool_store.py` | `DeployToolStore` — path prompt, calls the library reader; `add` raises |
| `src/ftp_sync/stores/registry.py` | `build_stores(..., deploy_config)` adds the store |
| `src/ftp_sync/main.py` | `--deploy-config PATH` |
| `src/ftp_sync/models.py` | `AppKind.DEPLOY_TOOL` (not writable) |

## Implementation (`python-ftp-account-readers`)

| File | Role |
|---|---|
| `src/ftp_account_readers/deploy_tool.py` | `is_deploy_tool_available`, `read_deploy_tool` — subprocess, JSON → `FtpAccount` |

## Tests

- `tests/unit/test_deploy_tool_store.py` — call of the library reader, path prompt with quotes
  and retry, relative paths (option and prompt), availability, source-only contract.
- `tests/test_deploy_tool.py` in `python-ftp-account-readers` — mapping, ports, missing JSON /
  failed exit, unknown `transferType`, availability.
- `tests/unit/test_deploy_tool_config.py` — `deploy_tool_path` missing / valid / invalid.
- `tests/integration/test_deploy_tool_export.py` — real deploy tool on a temp config, given as
  an absolute and a relative path; runs only with `FTP_SYNC_TEST_DEPLOY_TOOL` set to the
  deploy-tool folder.

## Not supported

- Importing several config files at once.
- Using the config file name as a folder.
