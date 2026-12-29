"""Contrôle le dépôt avant publication : python3 verifier.py"""
import json
import re
from pathlib import Path

RACINE = Path(__file__).resolve().parent
PUBLIES = ("github.com/zephmontcheu/second-cerveau-plugin", "raw.githubusercontent.com/zephmontcheu/second-cerveau-plugin")
IMAGES_BINAIRES = frozenset({".png", ".jpg", ".jpeg", ".webp"})

for nom in ("demarrage.txt", "rappel.txt"):
    texte = (RACINE / "claude" / nom).read_text(encoding="utf-8")
    assert texte.strip() and texte.isascii(), f"{nom} : vide, ou accents que Windows PowerShell abîmerait"

for chemin in RACINE.rglob("*.json"):
    json.loads(chemin.read_text(encoding="utf-8"))

for commande in re.findall(r"CLAUDE_PLUGIN_ROOT\}/([\w./-]+)", (RACINE / "claude/hooks/hooks.json").read_text(encoding="utf-8")):
    assert (RACINE / "claude" / commande).is_file(), f"hooks.json cite un fichier absent : {commande}"

for plugin in json.loads((RACINE / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))["plugins"]:
    assert (RACINE / plugin["source"] / ".claude-plugin/plugin.json").is_file(), f"plugin absent : {plugin['source']}"

for chemin in RACINE.rglob("*"):
    if not chemin.is_file() or ".git" in chemin.relative_to(RACINE).parts or chemin.suffix.lower() in IMAGES_BINAIRES:
        continue
    texte = chemin.read_text(encoding="utf-8")
    for url in re.findall(r"https?://([^\s\"'<>)`]+)", texte):
        assert url == "www.w3.org/2000/svg" or url.startswith(PUBLIES), f"{chemin.name} : adresse à ne pas publier ({url})"
    assert not re.search(r"\b[0-9a-f]{32}\b", texte), f"{chemin.name} : ressemble à une clé"

print("Dépôt prêt à publier.")
