"""Collect notices from locked crates.io archives, offline. Requires Python 3.11+."""

import argparse
import hashlib
import io
import os
from pathlib import Path, PurePosixPath
import re
import tarfile
import tomllib


HERE = Path(__file__).resolve().parent
LOCK = HERE.parent / "Cargo.lock"
CACHE = Path(os.environ.get("CARGO_HOME", Path.home() / ".cargo")) / "registry/cache"
CRATES_IO = "registry+https://github.com/rust-lang/crates.io-index"
NOTICE = re.compile(r"^(?:licen[cs]e|unlicense|copyright|copying|notice|patents)(?:$|[-._])", re.I)
PRIVATE = re.compile(
    rb"(?i)(?:[a-z]:[\\/](?:users|documents and settings)[\\/]|/(?:users|home)/[^/\s]+/"
    rb"|-----BEGIN [^\r\n-]*PRIVATE KEY-----|gh[pousr]_[a-zA-Z0-9]{30,}|github_pat_[\w]{40,}"
    rb"|AKIA[0-9A-Z]{16}|sk-(?:proj-)?[a-zA-Z0-9_-]{32,}|authorization:\s*bearer\s+\S+)"
)


def archive(name, checksum):
    # Only read archives authenticated against Cargo.lock. Never extract paths to disk.
    for path in sorted(CACHE.glob(f"*/{name}.crate")):
        raw = path.read_bytes()
        if hashlib.sha256(raw).hexdigest() == checksum:
            return raw
    return None


def collect(name, raw):
    notices = {}
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:gz") as package:
        manifest = tomllib.loads(package.extractfile(f"{name}/Cargo.toml").read().decode("utf-8"))
        metadata = manifest["package"]
        declared = metadata.get("license-file")
        for item in package:
            if not item.isfile():
                continue
            relative = PurePosixPath(item.name).relative_to(name)
            if not NOTICE.match(relative.name) and str(relative) != declared:
                continue
            document = package.extractfile(item).read()
            if document.strip():
                notices[relative.as_posix()] = document
    return metadata.get("license", "Ver arquivo da licença"), notices


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("destination", type=Path, nargs="?", default=HERE.parent / "target/pilot-notices")
    out = cli.parse_args().destination
    packages = tomllib.loads(LOCK.read_text(encoding="utf-8"))["package"]
    registry = sorted((p for p in packages if p.get("source") == CRATES_IO),
                      key=lambda p: (p["name"], p["version"]))
    unavailable, no_notice, sections = [], [], []
    quickjs = None
    count = 0
    for crate in registry:
        name = f"{crate['name']}-{crate['version']}"
        raw = archive(name, crate["checksum"])
        if raw is None:
            unavailable.append(name)
            continue
        license_id, notices = collect(name, raw)
        sections.append(f"\n{'=' * 72}\n{name}   ·   {license_id}\n".encode())
        if not notices:
            no_notice.append(name)
            sections.append(b"\n[Sem arquivo de aviso separado identificado.]\n")
        for path, body in sorted(notices.items()):
            sections.extend([f"\n--- {path} ---\n\n".encode(), body, b"\n"])
            count += 1
            if crate["name"] == "rquickjs-sys" and path == "quickjs/LICENSE":
                quickjs = body
    if not quickjs:
        raise SystemExit("Falta a licença original do QuickJS no cache verificado.")

    header = f"""Compound Design 2.0 · Avisos de dependências Rust

Este inventário cobre os arquivos de licença, avisos, direitos autorais e
patentes identificados nos pacotes de crates.io disponíveis no cache local.
Cada arquivo .crate incluído foi conferido pelo SHA-256 de Cargo.lock.
Os textos integrais abaixo mantêm os bytes de origem.

O inventário considera o arquivo de dependências de todas as plataformas.
Pode listar ferramentas de compilação, testes, opções e componentes que não
integram o executável recebido. O identificador de licença vem do manifesto
de cada pacote. Alguns avisos pertencem a componentes internos específicos.
As dependências Git e locais ficam fora desta coleta. Consulte também
LICENSE, LICENSE-paper-shaders e os demais arquivos da pasta licenses.

Pacotes de crates.io registrados no Cargo.lock   {len(registry)}
Arquivos .crate conferidos   {len(registry) - len(unavailable)}
Documentos incluídos   {count}

Pacotes sem arquivo .crate verificado no cache local ({len(unavailable)})
{', '.join(unavailable) or 'Nenhum'}

Pacotes verificados sem arquivo de aviso separado identificado ({len(no_notice)})
{', '.join(no_notice) or 'Nenhum'}
"""
    output = {"THIRD-PARTY-RUST.txt": header.encode() + b"".join(sections),
              "LICENSE-quickjs-ng": quickjs}
    for name, data in output.items():
        data.decode("utf-8")
        if PRIVATE.search(data) or str(HERE).encode() in data:
            raise SystemExit(f"Conteúdo potencialmente privado em {name}. Revise antes de gerar.")
    out.mkdir(parents=True, exist_ok=True)
    for name, data in output.items():
        (out / name).write_bytes(data)
        print(name, len(data), hashlib.sha256(data).hexdigest())
    print(f"{len(registry) - len(unavailable)}/{len(registry)} archives, {count} documents, "
          f"{len(no_notice)} packages without standalone notices")


if __name__ == "__main__":
    main()
