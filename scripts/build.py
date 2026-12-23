"""Build a reproducible directory candidate or check the pinned public archive."""
import argparse
import hashlib
import json
import re
import stat
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "plugins/m5stack"
SKILLS = {
    "m5stack-assistant", "m5stack-browser-simulator", "m5stack-firmware-query",
    "uiflow2-coder", "uiflow2-ui-designer",
}
FIXED_DATE = (2026, 10, 8, 0, 0, 0)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def sources():
    manifest = json.loads((PLUGIN / ".codex-plugin/plugin.json").read_text("utf-8"))
    version = manifest["version"]
    require(re.fullmatch(r"\d+\.\d+\.\d+", version), "Invalid version")
    require(manifest["name"] == "m5stack" and manifest["skills"] == "./skills/"
            and manifest["mcpServers"] == "./.mcp.json", "Check component paths")
    servers = json.loads((PLUGIN / ".mcp.json").read_text("utf-8"))
    require(servers == {"mcpServers": {"m5stack-docs": {
        "url": "https://mcp.m5stack.com/mcp",
        "extensions": {"com.openai": {"auth": {"type": "none"}}}
    }}}, "Check remote MCP configuration")
    cases = manifest["extensions"]["com.openai"]["review"]["test_cases"]
    require(len(cases["positive"]) == 5 and len(cases["negative"]) == 3, "Check review cases")
    lock = json.loads((PLUGIN / "skills-lock.json").read_text("utf-8"))["skills"]
    require(len(lock) == len(SKILLS) and {s["name"] for s in lock} == SKILLS, "Check skill names")
    allowed = {".codex-plugin/plugin.json", ".mcp.json", "LICENSE", "README.md",
               "THIRD_PARTY_NOTICES.md", "skills-lock.json",
               "licenses/uiflow-micropython-MIT.txt", "skills/m5stack-browser-simulator/LICENSE"}
    for field in ("logo", "logoDark", "composerIcon", "composerIconDark"):
        asset = manifest["interface"][field]
        require(re.fullmatch(r"\./assets/[a-z0-9-]+\.png", asset), field)
        allowed.add(asset[2:])
    for skill in SKILLS:
        allowed.add(f"skills/{skill}/agents/openai.yaml")
        for size in ("small", "large"):
            allowed.add(f"skills/{skill}/assets/icon-{size}.png")
    files = {}
    for path in sorted(PLUGIN.rglob("*")):
        rel = path.relative_to(PLUGIN).as_posix()
        require(not path.is_symlink(), rel)
        if path.is_dir():
            continue
        require(path.is_file(), rel)
        if rel not in allowed:
            supported = path.suffix in {".md", ".py", ".sh", ".ps1", ".mjs", ".js",
                                        ".yaml", ".txt", ".json"} or path.name == "LICENSE"
            require(rel.startswith("skills/") and "/." not in rel and supported, rel)
        files[rel] = (path.read_bytes(), 0o755 if path.stat().st_mode & 0o111 else 0o644)
    require(allowed <= files.keys(), "Missing package files")
    require({k.split("/")[1] for k in files if k.startswith("skills/")} == SKILLS, "Skill set")
    for item in lock:
        prefix = "skills/" + item["name"] + "/"
        entries = sorted((k[len(prefix):], sha(data)) for k, (data, _) in files.items()
                         if k.startswith(prefix))
        digest = sha("".join(f"{k}\0{h}\n" for k, h in entries).encode())
        require(prefix + "SKILL.md" in files and len(entries) == item["publishedFileCount"]
                and digest == item["publishedContentSha256"], "Check skill lock for " + item["name"])
    return f"m5stack-{version}.zip", {"m5stack/" + k: v for k, v in files.items()}


def verify(archive, files):
    with zipfile.ZipFile(archive) as z:
        require(len(z.infolist()) == len(files) and set(z.namelist()) == files.keys(), "ZIP paths")
        for entry in z.infolist():
            require((z.read(entry), (entry.external_attr >> 16) & 0o777) == files[entry.filename],
                    entry.filename)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Compare the pinned ZIP and sources")
    check = parser.parse_args().check
    name, files = sources()
    folder = ROOT / ("packages" if check else "dist")
    archive = folder / name
    checksums = folder / "SHA256SUMS.txt"
    if not check:
        folder.mkdir(exist_ok=True)
        with zipfile.ZipFile(archive, "w") as z:
            for path, (data, mode) in sorted(files.items(), key=lambda item: Path(item[0]).parts):
                info = zipfile.ZipInfo(path, date_time=FIXED_DATE)
                info.create_system = 3
                info.external_attr = (stat.S_IFREG | mode) << 16
                info.compress_type = zipfile.ZIP_DEFLATED
                z.writestr(info, data, compresslevel=9)
    verify(archive, files)
    line = f"{sha(archive.read_bytes())}  {name}"
    if check:
        require(line in checksums.read_text("utf-8").splitlines(), "Archive SHA-256 mismatch")
    else:
        checksums.write_text(line + "\n", encoding="utf-8")
    print(f"{len(files)} files checked. {line}")


if __name__ == "__main__":
    main()
