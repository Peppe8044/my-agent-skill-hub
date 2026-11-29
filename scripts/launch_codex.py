"""Launch Codex with the standalone GitHub MCP off unless explicitly selected."""
import argparse
import ctypes
import os
import shutil
import subprocess
import sys
from ctypes import wintypes
from pathlib import Path

TOKEN_ENV = "GITHUB_PAT_TOKEN"
CREDENTIAL_REL = Path("AgentHub/credentials/github-pat.enc")
GITHUB_OVERRIDE = (
    "mcp_servers.github={enabled=true,url='https://api.githubcopilot.com/mcp/',"
    "bearer_token_env_var='GITHUB_PAT_TOKEN',http_headers={'X-MCP-Readonly'='true'}}"
)


def credential_path(environ):
    local = environ.get("LOCALAPPDATA")
    return Path(local) / CREDENTIAL_REL if local else None


class Blob(ctypes.Structure):
    _fields_ = [("size", wintypes.DWORD), ("data", ctypes.POINTER(ctypes.c_ubyte))]


def load_dpapi(path):
    # ConvertFrom-SecureString without a key stores the DPAPI blob as hex.
    encoded = path.read_bytes()
    encoding = "utf-16" if encoded.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8-sig"
    encrypted = bytes.fromhex(encoded.decode(encoding))
    buffer = (ctypes.c_ubyte * len(encrypted)).from_buffer_copy(encrypted)
    source, output = Blob(len(encrypted), buffer), Blob()
    decrypt = ctypes.WinDLL("crypt32", use_last_error=True).CryptUnprotectData
    decrypt.argtypes = [ctypes.POINTER(Blob), ctypes.c_void_p, ctypes.c_void_p,
                        ctypes.c_void_p, ctypes.c_void_p, wintypes.DWORD, ctypes.POINTER(Blob)]
    decrypt.restype = wintypes.BOOL
    if not decrypt(ctypes.byref(source), None, None, None, None, 1, ctypes.byref(output)):
        raise OSError("DPAPI refused the credential")
    free = ctypes.WinDLL("kernel32").LocalFree
    free.argtypes = [ctypes.c_void_p]
    free.restype = ctypes.c_void_p
    try:
        token = ctypes.string_at(output.data, output.size).decode("utf-16-le")
        if not token or any(c.isspace() or c == "\x00" for c in token):
            raise ValueError("invalid token")
        return token
    finally:
        ctypes.memset(output.data, 0, output.size)
        free(output.data)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, default=Path.cwd())
    parser.add_argument("--standalone-github", action="store_true")
    parser.add_argument("--credential-path", type=Path)
    args = parser.parse_args(argv)
    project = args.project.resolve()
    if not project.is_dir():
        parser.error("the project directory is unavailable")
    codex = shutil.which("codex")
    if not codex:
        parser.error("Codex CLI is unavailable")
    env = {name: value for name, value in os.environ.items() if name.upper() != TOKEN_ENV}
    config = "mcp_servers.github.enabled=false"
    if args.standalone_github:
        path = args.credential_path or credential_path(env)
        if sys.platform != "win32" or path is None:
            parser.error("standalone GitHub requires a Windows DPAPI credential path")
        try:
            env[TOKEN_ENV] = load_dpapi(path)
        except (OSError, ValueError):
            parser.error("the GitHub DPAPI credential could not be loaded for this Windows user")
        config = GITHUB_OVERRIDE
    try:
        return subprocess.run([codex, "--sandbox", "workspace-write", "-a", "never", "-c", config],
                              cwd=project, env=env).returncode
    except OSError:
        parser.error("Codex CLI could not be started")


if __name__ == "__main__":
    raise SystemExit(main())
