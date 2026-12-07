#!/usr/bin/env python3
"""Open a fresh offline JOSM desktop with Saarelai test data and local resources."""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "scripts"))

from deploy import ReleaseError, contained_path, ensure_josm_core, load_registry
from generate_josm_test_data import generate


SOURCE_KEYS = {
    "preset": "taggingpreset.entries",
    "validator": "validator.org.openstreetmap.josm.data.validation.tests.MapCSSTagChecker.entries",
    "style": "mappaint.style.entries",
}
JVM_EXPORTS = [
    "--add-exports=java.base/sun.security.action=ALL-UNNAMED",
    "--add-exports=java.desktop/com.sun.imageio.plugins.jpeg=ALL-UNNAMED",
    "--add-exports=java.desktop/com.sun.imageio.spi=ALL-UNNAMED",
]


def check_java(java: str, minimum: int, directories: dict[str, Path]) -> list[str]:
    options = [*JVM_EXPORTS, *(f"-D{key}={path}" for key, path in directories.items())]
    probe = subprocess.run(
        [java, *options, "-XshowSettings:properties", "-version"],
        capture_output=True, text=True, errors="replace", timeout=15, check=False,
    )
    match = re.search(r'version "(\d+)(?:[.+-]|")', probe.stderr)
    if probe.returncode or not match or int(match[1]) < minimum:
        raise ReleaseError(f"Use --java to select Java {minimum} or newer.")
    properties = dict(re.findall(r"^\s+(\S+) = ([^\r\n]*)$", probe.stderr, re.MULTILINE))
    for key, path in directories.items():
        if properties.get(key) != str(path):
            raise ReleaseError(f"Java did not honor {key}; refusing to open an unisolated JOSM.")
    return options


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--java", default="java", help="Java executable (defaults to java on PATH)")
    parser.add_argument("--component", action="append", help="Catalog ID to load; repeat to select multiple")
    parser.add_argument("--driver", type=Path, help="Run a Java source-file UI test instead of waiting for the user")
    args = parser.parse_args()

    try:
        registry = load_registry()
        components = {item["id"]: item for item in registry["components"]}
        selected = args.component or [key for key, item in components.items() if item["kind"] in {"preset", "validator"}]
        sources: dict[str, list[Path]] = {}
        plugins: dict[str, Path] = {}
        for key in dict.fromkeys(selected):
            if key not in components:
                raise ReleaseError(f"Not a registered Saarelai component: {key}")
            item = components[key]
            if item["kind"] == "plugin":
                artifact = contained_path(ROOT, f"{item['path']}/{item['artifactPath']}")
                if not artifact.is_file():
                    raise ReleaseError(f"Build {key} with its Gradle wrapper first; missing {artifact}.")
                plugins[item["pluginName"]] = artifact
                continue
            path = contained_path(ROOT, f"{item['path']}/{item['sourceFile']}")
            if not path.is_file():
                raise ReleaseError(f"Missing source for {key}: {path}")
            sources.setdefault(item["kind"], []).append(path)
        if args.driver and not (args.driver.suffix == ".java" and args.driver.is_file()):
            raise ReleaseError("--driver must be an existing .java file.")

        cache = ROOT / ".cache" / "saarelai"
        cache.mkdir(parents=True, exist_ok=True)
        profile = Path(tempfile.mkdtemp(prefix="josm-sandbox-", dir=cache))
        directories = {
            "josm.pref": profile / "pref", "josm.userdata": profile / "data",
            "josm.cache": profile / "cache", "java.io.tmpdir": profile / "tmp",
        }
        options = check_java(args.java, registry["targetJosmJavaVersion"], directories)
        jar = ensure_josm_core(registry).resolve()
        for path in directories.values():
            path.mkdir()

        preferences = ET.Element(
            "preferences", xmlns="http://josm.openstreetmap.de/preferences-1.0",
            version=str(registry["josmValidation"]["version"]),
        )
        if plugins:
            plugin_dir = directories["josm.userdata"] / "plugins"
            plugin_dir.mkdir()
            enabled = ET.SubElement(preferences, "list", key="plugins")
            for name, artifact in plugins.items():
                shutil.copyfile(artifact, contained_path(plugin_dir, f"{name}.jar"))
                ET.SubElement(enabled, "entry", value=name)
        for kind, paths in sources.items():
            entries = ET.SubElement(preferences, "maps", key=SOURCE_KEYS[kind])
            urls = [str(path) for path in paths]
            if kind == "style":
                urls.insert(0, "resource://styles/standard/elemstyles.mapcss")
            for url in urls:
                entry = ET.SubElement(entries, "map")
                ET.SubElement(entry, "tag", key="url", value=url)
                ET.SubElement(entry, "tag", key="active", value="true")
        ET.ElementTree(preferences).write(directories["josm.pref"] / "preferences.xml", encoding="utf-8")

        fixture = profile / "josm-test-data.osm"
        dataset, totals = generate()
        dataset.write(fixture, encoding="utf-8", xml_declaration=True)
        print(f"JOSM sandbox: {profile}\nOpening {sum(totals.values())} cases with {len(selected)} local sources.",
              flush=True)

        entrypoint = ["--class-path", str(jar), str(args.driver.resolve())] if args.driver else ["-jar", str(jar)]
        startup = ["--offline=ALL", "--no-maximize", "--language=en", "--set=draw.splashscreen=false"]
        if not plugins:
            startup.append("--skip-plugins")
        command = [args.java, *options, *entrypoint, *startup, str(fixture)]
        return subprocess.run(command, check=False, timeout=60 if args.driver else None).returncode
    except (ReleaseError, OSError, ValueError, ET.ParseError, subprocess.TimeoutExpired) as error:
        parser.exit(1, f"JOSM sandbox: {error}\n")


if __name__ == "__main__":
    sys.exit(main())
