import os
from pathlib import Path
import re
import subprocess


ROOT = Path(__file__).parents[3]
SCRIPT = ROOT / "scripts" / "check-kinect-source"


def git(repo: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", "-C", str(repo), *args],
        check=True,
        capture_output=True,
        text=True,
    )
    return result.stdout.strip()


def create_checkout(tmp_path: Path) -> tuple[Path, str]:
    checkout = tmp_path / "KinectV1-Ros2"
    checkout.mkdir()
    subprocess.run(["git", "init", "-q", str(checkout)], check=True)
    git(checkout, "config", "user.name", "Talus-Droid Tests")
    git(checkout, "config", "user.email", "tests@example.invalid")
    (checkout / "driver.txt").write_text("validated source\n")
    git(checkout, "add", "driver.txt")
    git(checkout, "commit", "-q", "-m", "test fixture")
    return checkout, git(checkout, "rev-parse", "HEAD")


def write_repositories_file(path: Path, version: str) -> Path:
    repositories_file = path / "talus-droid.repos"
    repositories_file.write_text(
        "repositories:\n"
        "  src/KinectV1-Ros2:\n"
        "    type: git\n"
        "    url: git@github.com:felipedruzian/KinectV1-Ros2.git\n"
        f"    version: {version}\n"
    )
    return repositories_file


def run_verifier(repositories_file: Path, checkout: Path) -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    env["TALUS_DROID_REPOS_FILE"] = str(repositories_file)
    env["TALUS_KINECT_SOURCE_DIR"] = str(checkout)
    return subprocess.run([str(SCRIPT)], capture_output=True, text=True, env=env)


def test_manifest_pins_kinect_to_full_commit_sha():
    manifest = (ROOT / "talus-droid.repos").read_text()

    match = re.search(r"^\s+version:\s+([^\s]+)$", manifest, re.MULTILINE)

    assert match is not None
    assert re.fullmatch(r"[0-9a-f]{40}", match.group(1))


def test_check_kinect_source_accepts_clean_checkout_at_pinned_sha(tmp_path):
    checkout, commit = create_checkout(tmp_path)
    repositories_file = write_repositories_file(tmp_path, commit)

    result = run_verifier(repositories_file, checkout)

    assert result.returncode == 0
    assert f"Kinect source OK: HEAD={commit}" in result.stdout


def test_check_kinect_source_rejects_different_commit(tmp_path):
    checkout, commit = create_checkout(tmp_path)
    repositories_file = write_repositories_file(tmp_path, "f" * 40)

    result = run_verifier(repositories_file, checkout)

    assert result.returncode == 1
    assert f"expected {'f' * 40}, found {commit}" in result.stderr


def test_check_kinect_source_rejects_dirty_checkout(tmp_path):
    checkout, commit = create_checkout(tmp_path)
    repositories_file = write_repositories_file(tmp_path, commit)
    (checkout / "driver.txt").write_text("local runtime edit\n")

    result = run_verifier(repositories_file, checkout)

    assert result.returncode == 1
    assert "working tree is dirty" in result.stderr


def test_check_kinect_source_rejects_plain_directory_inside_another_repo(tmp_path):
    parent_checkout, commit = create_checkout(tmp_path)
    plain_directory = parent_checkout / "src" / "KinectV1-Ros2"
    plain_directory.mkdir(parents=True)
    repositories_file = write_repositories_file(tmp_path, commit)

    result = run_verifier(repositories_file, plain_directory)

    assert result.returncode == 1
    assert "checkout not found" in result.stderr
