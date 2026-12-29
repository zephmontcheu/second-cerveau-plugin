"""Retire l'ancienne synchronisation du second cerveau. Tout est rangé dans
~/.second-cerveau-ancienne-synchro, à recopier dans le dossier personnel pour revenir en arrière."""
import json
import shutil
from pathlib import Path

ANCIENS = ("second-cerveau-demarrage", "sync_consignes.py")
A_RETIRER = (
    ".claude/hooks/second-cerveau-demarrage.sh",
    ".claude/skills/second-cerveau",
    ".agents/skills/second-cerveau",
    ".gemini/config/hooks/second-cerveau/demarrage.py",
    ".local/share/second-cerveau",
    ".cache/second-cerveau",
    ".config/second-cerveau/sync.env",
)
RAPPEL_CODEX = (
    "Second cerveau : si ce tour produit un resultat concret, y compris dans une conversation reprise, "
    "applique la partie avancement du skill second-cerveau (tache existante, morceaux termines, side-quest sinon). "
    "Signale toute ecriture echouee."
)


def est_ancien(hook) -> bool:
    return isinstance(hook, dict) and any(nom in str(hook.get("command", "")) for nom in ANCIENS)


def nettoyer_claude(reglages: dict) -> dict:
    """Enlève nos hooks et garde tous les autres, même dans un groupe partagé."""
    hooks = reglages.get("hooks", {})
    for evenement in ("SessionStart", "UserPromptSubmit"):
        groupes = []
        for groupe in hooks.get(evenement, []):
            restants = [h for h in groupe.get("hooks", []) if not est_ancien(h)]
            if restants or not groupe.get("hooks"):
                groupes.append({**groupe, "hooks": restants} if "hooks" in groupe else groupe)
        if evenement in hooks:
            hooks[evenement] = groupes
        if evenement in hooks and not groupes:
            del hooks[evenement]
    return reglages


def nettoyer_antigravity(reglages: dict) -> dict:
    return {k: v for k, v in reglages.items() if k not in ("second-cerveau-demarrage", "second-cerveau-reprise")}


def nettoyer_codex(reglages: dict) -> dict:
    for groupe in reglages.get("hooks", {}).get("UserPromptSubmit", []):
        for hook in groupe.get("hooks", []):
            if est_ancien(hook):
                hook["command"] = f'echo "{RAPPEL_CODEX}"'
    return reglages


REGLAGES = {
    ".claude/settings.json": nettoyer_claude,
    ".gemini/config/hooks.json": nettoyer_antigravity,
    ".codex/hooks.json": nettoyer_codex,
}


def migrer(maison: Path) -> list[str]:
    sauvegarde = maison / ".second-cerveau-ancienne-synchro"
    if sauvegarde.exists():
        raise SystemExit(f"Déjà migré : {sauvegarde} existe. Rien n'a été modifié.")
    # Tout lire avant d'écrire : un fichier illisible arrête le script sans rien changer.
    contenus = {}
    for nom in REGLAGES:
        if (maison / nom).is_file():
            contenus[nom] = json.loads((maison / nom).read_text(encoding="utf-8"))

    actions = []
    sauvegarde.mkdir()
    for nom, contenu in contenus.items():
        avant = json.dumps(contenu)
        apres = REGLAGES[nom](contenu)
        if json.dumps(apres) == avant:
            continue
        copie = sauvegarde / nom
        copie.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(maison / nom, copie)
        (maison / nom).write_text(json.dumps(apres, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        actions.append(f"nettoyé : {nom}")
    for nom in A_RETIRER:
        source = maison / nom
        if source.exists() or source.is_symlink():
            copie = sauvegarde / nom
            copie.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(source), str(copie))
            actions.append(f"rangé : {nom}")
    return actions


if __name__ == "__main__":
    print("\n".join(migrer(Path.home())) or "Rien à retirer.")
