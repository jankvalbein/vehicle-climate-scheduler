"""Wait for all required CI jobs on the exact public release commit."""
import json
import os
from pathlib import Path
import subprocess
import time

WORKFLOWS = ("tests.yml", "frontend-browser.yml", "marketplace-validation.yml")
ROOT = Path(__file__).resolve().parents[1]


def api(path, **params):
    args = ["gh", "api", "--method", "GET", path]
    for key, value in params.items():
        args += ["-f", f"{key}={value}"]
    return json.loads(subprocess.check_output(args, text=True))


def main():
    repo = os.environ["GITHUB_REPOSITORY"]
    sha = os.environ["GITHUB_SHA"]
    assert repo == "jankvalbein/vehicle-climate-scheduler"
    assert os.environ["GITHUB_REF"] == "refs/heads/main"
    request = json.loads((ROOT / ".github/release-request.json").read_text())
    manifest = json.loads((ROOT / "custom_components/vehicle_climate_scheduler/manifest.json").read_text())
    version = request["version"]
    assert version == manifest["version"]
    assert version.count(".") == 2 and all(x.isdigit() for x in version.split("."))
    deadline = time.monotonic() + 35 * 60
    while time.monotonic() < deadline:
        runs = {}
        for workflow in WORKFLOWS:
            result = api(f"repos/{repo}/actions/workflows/{workflow}/runs",
                         head_sha=sha, event="push", branch="main", per_page=20)
            candidates = [r for r in result["workflow_runs"]
                          if r["head_sha"] == sha and r["event"] == "push"
                          and r["head_branch"] == "main"]
            if not candidates:
                continue
            run = max(candidates, key=lambda r: (r["run_number"], r["run_attempt"]))
            if run["status"] == "completed" and run["conclusion"] != "success":
                raise RuntimeError(f"{workflow} failed: {run['html_url']}")
            runs[workflow] = run
        print("CI:", {name: r["status"] + "/" + str(r["conclusion"])
                      for name, r in runs.items()}, flush=True)
        if len(runs) == len(WORKFLOWS) and all(r["conclusion"] == "success" for r in runs.values()):
            validation = runs["marketplace-validation.yml"]
            jobs = api(f"repos/{repo}/actions/runs/{validation['id']}/jobs", per_page=100)["jobs"]
            for name in ("hassfest", "hacs"):
                assert any(j["name"] == name and j["conclusion"] == "success" for j in jobs), name
            with open(os.environ["GITHUB_OUTPUT"], "a") as out:
                print(f"version={version}", file=out)
                print(f"regression_run={runs['tests.yml']['id']}", file=out)
            return
        time.sleep(30)
    raise TimeoutError("Required CI did not finish within the release gate window")


if __name__ == "__main__":
    main()
