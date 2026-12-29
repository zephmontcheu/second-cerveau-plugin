---
trigger: always_on
description: Quand et comment utiliser le serveur MCP second-cerveau.
---

# Second cerveau

Le second cerveau est disponible par le serveur MCP `second-cerveau`. Les instructions de ce serveur font foi : lis-les et suis-les.

- N'appelle pas ce serveur tant qu'aucune demande, aucun travail concret ni aucune information durable ne le justifie.
- Au premier usage, charge le skill `second-cerveau`, puis appelle `contexte()`.
- Dès qu'un tour produit un résultat concret, y compris dans une conversation reprise, applique la partie « avancement » du skill. Signale toute écriture échouée.
