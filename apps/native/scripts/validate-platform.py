#!/usr/bin/env python3
"""Exercise an extracted desktop package, its window and both MCP transports."""

import argparse
import base64
import hashlib
import json
import os
import platform
import signal
import socket
import subprocess
import sys
import tempfile
import time
import uuid
from http.client import HTTPConnection
from pathlib import Path


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def request(method, params, ident=1):
    return {"jsonrpc": "2.0", "method": method, "params": params, "id": ident}


INIT = request("initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                              "clientInfo": {"name": "platform-validation", "version": "1"}})
READY = {"jsonrpc": "2.0", "method": "notifications/initialized"}


def tool(tool_name, **arguments):
    return request("tools/call", {"name": tool_name, "arguments": arguments}, 2)


def result(reply, ident):
    require(reply.get("id") == ident and "result" in reply, f"MCP error: {reply.get('error')}")
    data = reply["result"]
    require(not data.get("isError"), f"Tool call failed: {str(data)[:300]}")
    return data


def check_identity(reply, version):
    info = result(reply, 1)["serverInfo"]
    require(info["name"] == "compound-design" and info["version"] == version, f"Wrong server: {info}")


def text_result(reply):
    block = result(reply, 2)["content"][0]
    require(block["type"] == "text", "Missing MCP text response")
    return json.loads(block["text"])


def stdio(launcher, env, version, call):
    lines = "".join(json.dumps(r) + "\n" for r in (INIT, READY, call))
    output = subprocess.run([launcher, "--stdio"], env=env, input=lines, text=True,
                            stdout=subprocess.PIPE, check=True, timeout=60).stdout
    hello, reply = [json.loads(line) for line in output.splitlines()]
    check_identity(hello, version)
    return text_result(reply)


def http(port, method, path, message=None, session=None, timeout=60):
    connection = HTTPConnection("127.0.0.1", port, timeout=timeout)
    try:
        headers = {"Content-Type": "application/json"}
        if session:
            headers["Mcp-Session-Id"] = session
        connection.request(method, path, json.dumps(message) if message else None, headers)
        response = connection.getresponse()
        body = response.read()
        require(response.status == (202 if message == READY else 200),
                f"{method} {path} HTTP {response.status}: {body[:200]!r}")
        return (json.loads(body) if body else None), response.getheader("Mcp-Session-Id")
    finally:
        connection.close()


def wait_for_desktop(process, port):
    deadline = time.monotonic() + 90
    while time.monotonic() < deadline:
        require(process.poll() is None, f"Desktop exited early ({process.returncode})")
        try:
            status, _ = http(port, "GET", "/ready", timeout=2)
            require(status.get("ready") is True, "Desktop is not ready")
            break
        except OSError:
            time.sleep(0.5)
    else:
        raise TimeoutError("Desktop did not answer /ready within 90 seconds")

    # The MCP endpoint alone does not prove a graphical window opened.
    if sys.platform == "darwin":
        source = """
        import CoreGraphics
        import Foundation
        let pid = Int(ProcessInfo.processInfo.environment["SMOKE_PID"]!)!
        for _ in 0..<60 {
            let rows = CGWindowListCopyWindowInfo([.optionOnScreenOnly, .excludeDesktopElements],
                                                   kCGNullWindowID) as? [[String: Any]] ?? []
            for row in rows {
                if row["kCGWindowOwnerPID"] as? Int == pid, row["kCGWindowLayer"] as? Int == 0,
                   let rect = row["kCGWindowBounds"] as? [String: NSNumber],
                   let w = rect["Width"], let h = rect["Height"], w.intValue >= 500, h.intValue >= 300 {
                    print("Visible desktop window: \\(w) x \\(h)")
                    exit(0)
                }
            }
            Thread.sleep(forTimeInterval: 0.5)
        }
        print("No visible desktop window. Check the WindowServer session.")
        exit(1)
        """
        subprocess.run(["xcrun", "swift", "-e", source], check=True, timeout=120,
                       env={**os.environ, "SMOKE_PID": str(process.pid)})
    else:
        for _ in range(60):
            windows = subprocess.run(["xdotool", "search", "--onlyvisible", "--pid", str(process.pid)],
                                     text=True, stdout=subprocess.PIPE, timeout=5)
            for window in windows.stdout.splitlines():
                geometry = subprocess.check_output(["xdotool", "getwindowgeometry", "--shell", window],
                                                   text=True, timeout=5)
                dimensions = dict(line.split("=", 1) for line in geometry.splitlines())
                if int(dimensions["WIDTH"]) >= 500 and int(dimensions["HEIGHT"]) >= 300:
                    print("Visible desktop window:", dimensions["WIDTH"], "x", dimensions["HEIGHT"])
                    return
            time.sleep(0.5)
        raise TimeoutError("No visible desktop window in the X11 session")


def exercise(port, version, design, marker, evidence):
    hello, session = http(port, "POST", "/mcp", INIT)
    check_identity(hello, version)
    require(session, "Missing HTTP MCP session")

    def send(message):
        return http(port, "POST", "/mcp", message, session)[0]

    send(READY)
    catalog = result(send(request("tools/list", {})), 1)["tools"]
    require({"context", "design", "writeHtml", "inspect", "getWebScreenshot"} <= {t["name"] for t in catalog},
            "Missing MCP tools")
    entries = text_result(send(tool("context", op="listDesigns")))
    require(any(d["id"] == design and d["name"] == marker for d in entries),
            "HTTP and stdio do not point to the same isolated library")
    html = ('<main style="display:flex;flex-direction:column;box-sizing:border-box;'
            'width:640px;height:360px;padding:36px;background:#152238;color:white">'
            '<div style="font-size:18px;font-weight:600">Compound Design</div>'
            '<div style="margin-top:44px;font-size:16px;color:#b8c6df">Project overview</div>'
            '<div style="margin-top:6px;font-size:42px;font-weight:700">24 projects</div>'
            '<div style="margin-top:16px;height:8px;border-radius:4px;background:#34455e">'
            '<div style="width:75%;height:8px;border-radius:4px;background:#70e4c2"></div></div>'
            '<div style="margin-top:12px;font-size:16px;color:#b8c6df">18 complete · 6 in progress</div>'
            f'<div style="margin-top:26px;font-size:14px;color:#b8c6df">{marker}</div></main>')
    edit = text_result(send(tool("writeHtml", designId=design, expectedRevision=0, html=html)))
    require(edit["revision"] == 1 and len(edit["rootIds"]) == 1, "Unexpected edit or revision")
    root = edit["rootIds"][0]
    capture = send(tool("getWebScreenshot", designId=design, rootId=root, width=640))
    image, details = result(capture, 2)["content"][:2]
    require(image["type"] == "image" and image["mimeType"] == "image/png", "Expected a PNG")
    meta = json.loads(details["text"])
    png = base64.b64decode(image["data"], validate=True)
    require(png.startswith(b"\x89PNG\r\n\x1a\n") and png.endswith(b"IEND\xaeB\x60\x82"), "Truncated PNG")
    size = [int.from_bytes(png[i:i+4], "big") for i in (16, 20)]
    require(size == [meta["width"], meta["height"]] == [640, 360], f"Unexpected frame size: {size}")
    require(meta["target"]["rootId"] == root and meta["revision"] == 1, "Stale screenshot")
    (evidence / "frame.png").write_bytes(png)
    http(port, "DELETE", "/mcp", session=session)


def smoke(package, version, archive, home, profile):
    mac = sys.platform == "darwin"
    binary = package / ("Contents/MacOS/Compound Design" if mac else "bin/compound-design")
    launcher = binary.with_name("compound-design-mcp")
    resources = package / "Contents/Resources" if mac else package
    for notice in ("LICENSE", "LICENSE-paper-shaders", "licenses/LICENSE-rune",
                   "licenses/crates/compound-design-kits/LICENSE-bundled.txt"):
        require((resources / notice).stat().st_size > 0, f"Missing {notice}")
    library = home / "test library"
    library.mkdir()
    env = {**os.environ, "HOME": str(home), "COMPOUND_DESIGN_DATA_DIR": str(library),
           "XDG_CACHE_HOME": str(home / ".cache"), "XDG_DATA_HOME": str(home / ".local/share"),
           "XDG_CONFIG_HOME": str(home / ".config")}
    env.pop("COMPOUND_DESIGN_SQLITE_PATH", None)
    env.pop("COMPOUND_DESIGN_MCP_ADDR", None)
    banner = subprocess.check_output([binary, "--version"], env=env, text=True, timeout=30).strip()
    expected = f"Compound Design Dev {version}" if profile == "dev" else f"Compound Design {version} (stable)"
    require(banner == expected, f"Unexpected version: {banner}")
    if not mac:
        subprocess.run([package / "install-desktop.sh"], env=env, timeout=30, check=True)
        entry = (home / ".local/share/applications/design.compound.desktop").read_text()
        require(f'Exec="{binary}"' in entry and "Name=Compound Design" in entry, "Invalid desktop entry")

    marker = "Desktop validation " + uuid.uuid4().hex[:12]
    design = stdio(launcher, env, version, tool("design", op="createDesign", name=marker))["id"]
    require((library / "compound-design.db").is_file(), "Library was not isolated")
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    env["COMPOUND_DESIGN_MCP_ADDR"] = f"127.0.0.1:{port}"
    process = subprocess.Popen([binary], env=env, cwd=home, start_new_session=True)
    try:
        wait_for_desktop(process, port)
        exercise(port, version, design, marker, archive.parent)
        require(process.poll() is None, "Desktop closed during the smoke test")
    finally:
        if process.poll() is None:
            os.killpg(process.pid, signal.SIGTERM)
            try:
                process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                os.killpg(process.pid, signal.SIGKILL)
                process.wait(timeout=10)

    saved = stdio(launcher, env, version, tool("inspect", op="getWebDocument", designId=design))
    nodes = saved["document"]["nodes"].values()
    require(saved["revision"] == 1 and any(n.get("text") == marker for n in nodes),
            "The HTTP edit did not survive a new stdio process")
    digest = hashlib.sha256()
    with archive.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    report = {"version": version, "profile": profile, "system": platform.system(), "architecture": platform.machine(),
              "archive": archive.name, "sha256": digest.hexdigest(), "commit": os.getenv("GITHUB_SHA"),
              "checks": ["version", "window", "ready", "stdio", "http", "writeHtml", "png", "reopen"]}
    print(json.dumps(report))
    (archive.parent / "validation.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    require(sys.platform in ("darwin", "linux"), "Run on macOS or Linux")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", type=Path)
    parser.add_argument("version")
    parser.add_argument("archive", type=Path)
    parser.add_argument("--profile", choices=["stable", "dev"], default="stable")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="compound-platform-") as temp:
        smoke(args.package.resolve(), args.version, args.archive.resolve(), Path(temp).resolve(), args.profile)
