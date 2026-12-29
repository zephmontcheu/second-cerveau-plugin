"""python3 migration/test_retirer.py"""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPT = Path(__file__).with_name("retirer_ancienne_synchro.py")
AUTRE = {"type": "command", "command": "bash ~/autre.sh"}


def lancer(maison: Path):
    """Lance le script par l'entrée standard, comme sur une vraie machine."""
    env = {**os.environ, "HOME": str(maison), "USERPROFILE": str(maison), "PYTHONUTF8": "1"}
    return subprocess.run([sys.executable, "-"], input=SCRIPT.read_text(encoding="utf-8"),
                          capture_output=True, text=True, encoding="utf-8", env=env)


def ecrire(chemin: Path, contenu) -> None:
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_text(contenu if isinstance(contenu, str) else json.dumps(contenu), encoding="utf-8")


def lire(chemin: Path):
    return json.loads(chemin.read_text(encoding="utf-8"))


with tempfile.TemporaryDirectory() as dossier:
    maison = Path(dossier)
    demarrage = {"type": "command", "command": "bash ~/.claude/hooks/second-cerveau-demarrage.sh"}
    windows = {"type": "command", "command": 'python "C:\\x\\sync_consignes.py" --format claude --rappel'}
    reglages = {"theme": "dark", "hooks": {
        "SessionStart": [{"matcher": "startup", "hooks": [AUTRE]}, {"hooks": [demarrage, AUTRE]}],
        "UserPromptSubmit": [{"hooks": [windows]}],
        "Stop": [{"hooks": [AUTRE]}],
    }}
    ecrire(maison / ".claude/settings.json", reglages)
    ecrire(maison / ".gemini/config/hooks.json", {"second-cerveau-demarrage": {}, "second-cerveau-reprise": {}, "second-cerveau-erreurs-mcp": {"a": 1}})
    ecrire(maison / ".codex/hooks.json", {"hooks": {"UserPromptSubmit": [{"hooks": [windows, AUTRE]}]}})
    ecrire(maison / ".claude/skills/second-cerveau/SKILL.md", "ancien")
    ecrire(maison / ".gemini/config/hooks/second-cerveau/erreurs_mcp.py", "à garder")
    ecrire(maison / ".config/aw-second-cerveau.env", "à garder")

    r = lancer(maison)
    assert r.returncode == 0, r.stderr
    assert lire(maison / ".claude/settings.json") == {"theme": "dark", "hooks": {
        "SessionStart": [{"matcher": "startup", "hooks": [AUTRE]}, {"hooks": [AUTRE]}],
        "Stop": [{"hooks": [AUTRE]}],
    }}
    assert lire(maison / ".gemini/config/hooks.json") == {"second-cerveau-erreurs-mcp": {"a": 1}}
    [codex, autre] = lire(maison / ".codex/hooks.json")["hooks"]["UserPromptSubmit"][0]["hooks"]
    rappel = (SCRIPT.parent.parent / "claude/rappel.txt").read_text(encoding="utf-8").strip()
    assert codex["command"] == f'echo "{rappel}"' and autre == AUTRE
    assert not (maison / ".claude/skills/second-cerveau").exists()
    assert (maison / ".gemini/config/hooks/second-cerveau/erreurs_mcp.py").exists()
    assert (maison / ".config/aw-second-cerveau.env").exists()
    sauvegarde = maison / ".second-cerveau-ancienne-synchro"
    assert lire(sauvegarde / ".claude/settings.json") == reglages
    assert (sauvegarde / ".claude/skills/second-cerveau/SKILL.md").read_text(encoding="utf-8") == "ancien"
    assert lancer(maison).returncode != 0, "un second passage doit refuser d'écraser la sauvegarde"

with tempfile.TemporaryDirectory() as dossier:
    maison = Path(dossier)
    ecrire(maison / ".claude/settings.json", "{illisible")
    ecrire(maison / ".claude/skills/second-cerveau/SKILL.md", "ancien")
    assert lancer(maison).returncode != 0
    assert (maison / ".claude/skills/second-cerveau/SKILL.md").exists(), "rien ne doit bouger si un réglage est illisible"
    assert not (maison / ".second-cerveau-ancienne-synchro").exists()

print("Migration vérifiée.")
