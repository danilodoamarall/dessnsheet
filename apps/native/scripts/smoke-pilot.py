"""Exercise a debug or tooling-enabled build in a disposable profile without an IDE or AI key."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import tempfile
import tomllib

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("executable", type=Path)
parser.add_argument("report", type=Path)
args = parser.parse_args()
app = args.executable.resolve(strict=True)
launcher = app.with_name("compound-design-mcp.exe")
assert launcher.is_file()
report = args.report.resolve()
report.mkdir(exist_ok=False, parents=True)


def run(home):
    library = home / "Biblioteca de teste"
    env = {k: v for k, v in os.environ.items() if k.upper() in {
        "PATH", "SYSTEMROOT", "WINDIR", "COMSPEC", "PATHEXT", "PROGRAMFILES", "PROGRAMFILES(X86)",
        "PROGRAMW6432", "SYSTEMDRIVE", "NUMBER_OF_PROCESSORS", "PROCESSOR_ARCHITECTURE", "PROGRAMDATA",
    }}
    for key, folder in {
        "HOME": home, "USERPROFILE": home, "APPDATA": home / "roaming", "LOCALAPPDATA": home / "local",
        "TEMP": home / "tmp", "TMP": home / "tmp", "RUNE_DIRS_ROOT": home / "rune",
        "COMPOUND_DESIGN_DATA_DIR": library,
    }.items():
        folder.mkdir(parents=True, exist_ok=True)
        env[key] = str(folder)
    env["COMPOUND_DESIGN_MCP_ADDR"] = "127.0.0.1:0"
    env["GIT_CEILING_DIRECTORIES"] = str(home)
    settings = library / "settings.json"
    settings.write_text('{"language":"pt-BR","backgroundAgents":false}', encoding="utf-8")
    agent = home / ".codex/config.toml"
    agent.parent.mkdir()
    agent.write_bytes(b'model = "test-model"\n')
    other = home / ".claude.json"
    other.write_bytes(b'{"unrelated":true}')

    def execute(cmd, data=None):
        result = subprocess.run(cmd, cwd=home, env=env, capture_output=True, input=data, timeout=120,
                                creationflags=subprocess.CREATE_NO_WINDOW)
        if result.returncode:
            raise RuntimeError(f"{cmd[0]}: {result.returncode}: {result.stderr[-700:]!r}")
        return result.stdout

    def screen(name, keys=(), scene="welcome", size="1100x760"):
        tree = home / "tree.json"
        command = [app, "--size", size, "--scale", "1", "--scene", scene, "--tree", tree,
                   "--snap", report / (name + ".png"), "--settle"]
        if keys:
            script = home / "clicks.json"
            script.write_text(json.dumps([{"type": "click", "key": k, "t": 0.70 * i}
                                          for i, k in enumerate(keys, 1)]))
            command.extend(["--script", script, "--at", str(0.70 * (len(keys) + 1))])
        execute(command)
        text = tree.read_text(encoding="utf-8")
        json.loads(text)
        print(name, "OK", flush=True)
        return text

    intro = screen("01-welcome")
    assert "Boas-vindas ao Compound Design" in intro
    through_setup = ["welcome/next", "welcome/continue"]
    chooser = screen("02-agents", through_setup, size="960x620")
    assert "welcome/agent/codex" in chooser and "Detectado" in chooser
    assert "welcome/transport/http" not in chooser and "welcome/copy" not in chooser
    assert agent.read_bytes() == b'model = "test-model"\n'
    connected = screen("03-connected", through_setup + ["welcome/agent/codex"])
    assert "Reinicie o Codex" in connected
    assert other.read_bytes() == b'{"unrelated":true}'
    config = tomllib.loads(agent.read_text(encoding="utf-8"))
    assert config["model"] == "test-model"
    server = config["mcp_servers"]["compound-design"]
    assert Path(server["command"]).samefile(launcher)
    assert "--stdio" in server["args"]
    expected_db = library / "compound-design.db"
    assert any(a.startswith("--database=") and Path(a.split("=", 1)[1]).samefile(expected_db)
               for a in server["args"])

    def call(tool, arguments):
        messages = [
            {"id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18",
                "clientInfo": {"name": "pilot-first-run", "version": "1"}, "capabilities": {}}},
            {"method": "notifications/initialized"},
            {"id": 2, "method": "tools/call", "params": {"name": tool, "arguments": arguments}},
        ]
        data = "".join(json.dumps({"jsonrpc": "2.0", **msg}) + "\n" for msg in messages).encode()
        response = execute([server["command"], *server["args"]], data)
        reply = next(obj for obj in map(json.loads, response.splitlines()) if obj.get("id") == 2)
        result = reply["result"]
        assert not result.get("isError"), str(result)[:250]
        return json.loads(next(c["text"] for c in result["content"] if c["type"] == "text"))

    def designs():
        return call("context", {"op": "listDesigns"})

    assert designs() == []
    shelf = screen("04-home", scene="home-light", size="960x620")
    examples = ["dashboard", "mobile", "landing", "admin"]
    assert all("home/example/" + key in shelf for key in examples)
    seen = set()
    counts = {}
    for number, key in enumerate(examples + ["dashboard"], 1):
        screen(f"0{number + 4}-{key}", ["home/example/" + key], "home-light", "1360x900")
        copies = designs()
        assert len(copies) == number, (key, len(copies))
        new = next(d for d in copies if d["id"] not in seen)
        seen.add(new["id"])
        document = call("inspect", {"op": "getWebDocument", "designId": new["id"]})
        count = len(document["document"]["nodes"])
        assert count >= 30 and document["revision"] == 1, (key, count)
        counts[new["name"]] = count
    assert len(counts) == 5
    assert not (library / "crash.log").exists()
    (report / "checks.json").write_text(json.dumps(counts, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Connected through generated configuration, saved five independent examples", counts)


with tempfile.TemporaryDirectory(prefix="cd-onboarding-") as temp:
    run(Path(temp))
