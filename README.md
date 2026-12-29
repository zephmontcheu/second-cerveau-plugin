# second-cerveau-plugin

Relie Claude Code et Antigravity au serveur MCP `second-cerveau`. Ce dépôt ne contient aucune règle métier : le serveur les fournit.

## Installer

**Claude (claude.ai et Claude Code).** Sur claude.ai : Personnaliser → Plugins → Ajouter une marketplace → `zephmontcheu/second-cerveau-plugin`. Active la synchronisation automatique, puis installe `second-cerveau`.

Sans claude.ai, une fois par machine :

```bash
claude plugin marketplace add zephmontcheu/second-cerveau-plugin
claude plugin install second-cerveau@second-cerveau-plugin
```

Active ensuite la mise à jour automatique dans `/plugin` → Marketplaces → `second-cerveau-plugin`.

**Antigravity.**

```bash
agy plugin install https://github.com/zephmontcheu/second-cerveau-plugin
```

Antigravity ne met pas ce plugin à jour seul : relance cette commande quand `rules/` ou `skills/` change.

## Modifier

Lance `python3 verifier.py` avant de pousser. Si `rules/` ou `skills/` change, augmente aussi `version` dans `plugin.json`.
