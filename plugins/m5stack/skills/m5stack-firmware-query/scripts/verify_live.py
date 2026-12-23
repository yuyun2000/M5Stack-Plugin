#!/usr/bin/env python3
"""Verify all public CLI commands using real browser requests, without writes."""

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
import sys


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", required=True)
    args = parser.parse_args()
    output = Path(args.output_dir).resolve()
    skill = Path(__file__).resolve().parent.parent
    require(not output.is_relative_to(skill), "Keep evidence outside the skill package")
    output.mkdir(parents=True, exist_ok=True)
    require(not (output / "results.json").exists(), "Choose a new evidence directory")
    script = Path(__file__).with_name("m5stack_firmware_query.py")
    report = {"startedAt": datetime.now(timezone.utc).isoformat(), "passed": False, "queries": []}

    def save():
        (output / "results.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    def run(name, *command):
        result = subprocess.run(
            [sys.executable, "-X", "utf8", "-B", str(script), *command,
             "--base-url", "https://burner.m5stack.com"],
            capture_output=True, encoding="utf-8", timeout=240,
        )
        try:
            payload = json.loads(result.stdout)
        except ValueError:
            payload = {"error": result.stdout + result.stderr}
        (output / f"{name}.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        rows = payload.get("rows", payload.get("data", payload.get("results", payload.get("recommendations"))))
        passed = result.returncode == 0 and str(payload.get("code")) in ("0", "200")
        entry = {"name": name, "command": list(command), "passed": passed,
                 "time": datetime.now(timezone.utc).isoformat(), "exitCode": result.returncode,
                 "count": len(rows) if isinstance(rows, list) else None, "total": payload.get("total"),
                 "requestId": payload.get("requestId"), "error": payload.get("error")}
        report["queries"].append(entry)
        save()
        print(json.dumps(entry, ensure_ascii=True), flush=True)
        require(passed, f"Query failed: {name}; see its evidence JSON")
        return payload

    try:
        devices = run("devices", "devices")["data"]
        core = next(x for x in devices if x["deviceName"] == "CoreS3")
        device_id = str(core["deviceId"])
        by_slug = run("device-by-slug", "device-by-slug", core["deviceSlug"])["data"]
        require(str(by_slug["deviceId"]) == device_id, "Device slug resolved to a different device")
        categories = [run(f"categories-{lang}", "categories", "--language", lang)["data"] for lang in ("US", "CN", "JP")]
        require(all(categories), "Expected category records")
        require(all({x["categoryId"] for x in rows} == {x["categoryId"] for x in categories[0]} for rows in categories), "Category identifiers differ by language")
        search = run("search", "search", "--device-name", "CoreS3", "--keyword", "UIFlow2", "--page-size", "10")
        card = next(x for x in search["rows"] if x["firmwareName"] == "UIFlow2.0 CoreS3")
        require(any(str(x["deviceId"]) == device_id for x in card["supportedDevices"]), "Search device filter mismatch")
        firmware_id = str(card["firmwareId"])
        detail = run("detail", "detail", firmware_id)["data"]
        versions = run("versions", "versions", firmware_id)["data"]
        require(str(detail["firmwareId"]) == firmware_id, "Detail ID mismatch")
        version = detail["currentVersion"]["versionName"]
        require(card["currentVersion"]["versionName"] == version, "List/detail version mismatch")
        require(any(x.get("current") and x["versionName"] == version for x in versions), "Current version missing from history")
        authors = run("developers", "developers", "--keyword", "m5stack", "--page-size", "5")["rows"]
        developer_id = str(authors[0]["developerId"])
        author = run("developer", "developer", developer_id)["data"]
        require(str(author["developerId"]) == developer_id, "Developer ID mismatch")
        run("developer-firmwares", "developer-firmwares", developer_id, "--page-size", "5")
        uiflow = run("uiflow2", "uiflow2")["data"]
        require(any(x["firmwareName"] == "UIFlow2.0 CoreS3" and x["versionName"] == version for x in uiflow), "UIFlow2/detail version mismatch")
        for kind in ("weekly", "all-time"):
            ranks = run(f"ranking-{kind}", "ranking", "--kind", kind, "--limit", "10")["data"]
            require(0 < len(ranks) <= 10, "Invalid ranking result size")
        intent = run("intent-search", "intent-search", "--device-name", "CoreS3", "--detail-limit", "2")
        require(not intent["detailErrors"], "Intent detail enrichment failed")
        require(intent["matchedTotal"] == len(intent["results"]), "Intent match count mismatch")
        suggestions = run("recommend-device", "recommend-device", "--device-name", "CoreS3", "--sample-size", "5", "--detail-limit", "2", "--limit", "3")
        require(0 < len(suggestions["recommendations"]) <= 3, "Invalid device suggestions")
        empty = run("empty-search", "search", "--keyword", "no-match-verify-5a13dd3026")
        require(empty["total"] == 0 and empty["rows"] == [], "No-match query did not return an empty page")
        first = run("page60", "search", "--device-id", device_id, "--page-size", "60")
        second = run("page2", "search", "--device-id", device_id, "--page-size", "30", "--page", "2")
        require([x["firmwareId"] for x in first["rows"][30:60]] == [x["firmwareId"] for x in second["rows"]], "Pagination mismatch; catalog may have changed during verification")
        report["passed"] = True
        report["checks"] = ["device identity", "category IDs", "device filter", "list/detail/history/UIFlow2 version", "developer identity", "ranking size", "derived query results", "empty result", "pagination"]
    except Exception as exc:
        report["error"] = f"{type(exc).__name__}: {exc}"
    finally:
        report["finishedAt"] = datetime.now(timezone.utc).isoformat()
        save()
    print(json.dumps({"passed": report["passed"], "queries": len(report["queries"]), "error": report.get("error"), "evidence": str(output)}, ensure_ascii=True))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
