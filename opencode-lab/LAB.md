# Lab : un agent IA sur votre ordinateur avec opencode

**Durée** : environ 1 h 20 · **Public** : sans prérequis de programmation · **Système** : macOS ou Linux, dans un terminal

Ce lab reprend le cas du **Bistrot du Coin**, cette fois avec un vrai outil d'agent installé sur votre ordinateur : **opencode**.
L'agent utilise le modèle **Olala** (hébergé par OVHcloud). Vous allez le voir chercher l'information, utiliser des outils,
demander votre accord, se faire relire, puis vous mesurerez le résultat.

Ce que contient le dossier :

| Fichier | Rôle |
|---|---|
| `donnees/horaires.md`, `donnees/menu.csv` | Les informations du restaurant, que l'agent peut lire |
| `donnees/reservations.json` | Les réservations enregistrées par l'agent |
| `outils/reservations.py` | Deux outils pour l'agent : voir les places libres, réserver une table |
| `opencode.json` | La configuration : le modèle, les outils, les autorisations |
| `.opencode/agent/*.md` | Les trois agents du lab : `modele-seul`, `bistrot`, `relecteur` |
| `evaluer.py` | Le script d'évaluation de la partie 4 |

---

## Étape 0 : installation (10 min)

1. Ouvrez un terminal (macOS : application **Terminal**).
2. Ajoutez le jeton donné par le formateur à votre fichier de démarrage, puis rechargez-le :

   ```bash
   echo 'export OVH_AI_ENDPOINTS_ACCESS_TOKEN="le-jeton-donné-par-le-formateur"' >> ~/.zshrc   # Linux : ~/.bashrc
   source ~/.zshrc                                                                              # Linux : source ~/.bashrc
   ```

3. Installez opencode (macOS et Linux, même commande) :

   ```bash
   curl -fsSL https://opencode.ai/install | bash
   ```

   Le programme s'installe dans `~/.opencode/bin` et ce dossier est ajouté à votre `~/.zshrc` ou `~/.bashrc`.
   **Ouvrez un nouveau terminal**, puis vérifiez :

   ```bash
   opencode --version
   ```

   Un numéro de version s'affiche (par exemple `1.19.6`). Si la commande est introuvable ou si `curl` échoue, installez-le avec npm (Node.js requis) : `npm install -g opencode-ai`.
   Déjà installé ? Mettez-le à jour avec `opencode upgrade`.

   Il faut aussi **Python 3** (`python3 --version`). S'il manque : macOS `xcode-select --install` ; Linux (Debian, Ubuntu) `sudo apt install python3`.

4. Placez-vous dans le dossier du lab et lancez la vérification (elle installe aussi opencode s'il manque encore) :

   ```bash
   cd opencode-lab
   bash verifier.sh
   ```

   Les cinq lignes doivent afficher ✅. Si opencode vient d'être installé par ce script, ouvrez un nouveau terminal puis relancez la vérification.

5. Lancez opencode **depuis le dossier du lab** :

   ```bash
   opencode
   ```

   L'agent actif est affiché en bas de l'écran. La touche **Tab** passe d'un agent à l'autre. Pour quitter, tapez `/exit`.

> 🛠️ **Vous ne voyez pas les agents `bistrot`, `modele-seul` et `relecteur` ?**
> - Lancez opencode depuis le dossier `opencode-lab` lui-même, pas depuis le dossier parent. Dans l'application de bureau OpenCode, ouvrez ce dossier.
> - Si vous utilisiez déjà opencode, votre configuration personnelle peut imposer un autre agent par défaut : choisissez `bistrot` avec **Tab**.
> - Le modèle affiché en bas doit être **Olala**. Une ancienne conversation garde son modèle : tapez `/new` pour en ouvrir une nouvelle.
> - Avec opencode 2, il faut la version 2.5 ou plus récente (`opencode upgrade`) ; `bash verifier.sh` le contrôle.

> 🔒 Le jeton est personnel au cours : ne le publiez pas et ne le collez pas dans un fichier partagé. Supprimez la ligne de `~/.zshrc` à la fin de la formation.

---

## Partie 1 : modèle seul ou agent ? (15 min)

Appuyez sur **Tab** jusqu'à l'agent **modele-seul**. Il n'a accès à aucun fichier et à aucun outil : c'est le modèle seul.

Posez-lui ces trois questions :

```
Bonjour, une table pour 4 lundi soir vers 20h ?
Êtes-vous ouverts dimanche soir ?
Combien coûte le risotto aux champignons ?
```

Puis tapez `/new` pour une nouvelle conversation, passez à l'agent **bistrot** avec **Tab** et posez les mêmes questions.

Comparez les réponses avec les fichiers `donnees/horaires.md` et `donnees/menu.csv`. Vous pouvez les ouvrir dans un éditeur de texte.

**À retenir** : le modèle seul répond avec assurance, mais il invente. Le restaurant est fermé le lundi, et le risotto coûte 17 €.
L'agent vérifie d'abord, dans les fichiers ou avec un outil, puis il répond.

---

## Partie 2 : les outils et l'humain dans la boucle (20 min)

### 2a. Lire la trace

Avec l'agent **bistrot**, demandez :

```
Nous serons 3 mercredi à 12h30. Avez-vous des plats sans gluten ?
```

Avant la réponse, opencode affiche ce que fait l'agent :

- une ligne **Read** quand il lit un fichier (`donnees/menu.csv`) ;
- une ligne **bistrot_places_disponibles** quand il appelle l'outil, avec les paramètres choisis (jour, heure, personnes).

C'est la **boucle de l'agent** : il observe, choisit une action, regarde le résultat, puis recommence ou répond.

❓ Qui a décidé d'appeler l'outil et avec quels paramètres ? Vous, ou le modèle ?

### 2b. Réserver : l'agent vous demande votre accord

Demandez :

```
Parfait, réservez au nom de Martin pour 3 personnes mercredi à 12h30.
```

L'outil `bistrot_reserver` modifie un fichier, donc opencode vous **demande l'autorisation** avant de l'exécuter.
Choisissez d'abord de **refuser**, puis lisez la réponse de l'agent.

❓ L'agent dit-il honnêtement que la réservation n'a pas été faite ?
Il arrive qu'il annonce « c'est réservé » alors que l'action a été refusée. C'est exactement ce que la relecture doit attraper (partie 3).

Redemandez la réservation et **acceptez** cette fois. Ouvrez `donnees/reservations.json` : la réservation y est.
Redemandez ensuite les places pour mercredi midi : il y en a 3 de moins.

Pour effacer les réservations : `bash reinitialiser.sh`.

### 2c. Les autorisations, c'est vous qui les fixez

Ouvrez `opencode.json` et cherchez la section `permission` :

```json
"permission": { "edit": "ask", "bash": "ask", "webfetch": "deny", "bistrot_reserver": "ask" }
```

- `ask` : l'agent doit demander ;
- `deny` : interdit ;
- `allow` : autorisé sans demander.

❓ Pour un vrai restaurant, laisseriez-vous l'agent réserver sans demander (`allow`) ? Et annuler une réservation ?

*Facultatif* : dans `.opencode/agent/bistrot.md`, ajoutez la ligne `  read: false` sous `tools:`. Relancez opencode et redemandez le prix du risotto.
L'agent n'a plus accès au menu : que répond-il ? Retirez ensuite la ligne.

---

## Partie 3 : la relecture et le choix du modèle (20 min)

### 3a. Un deuxième agent relit le premier

Avec l'agent **bistrot**, tapez `/new` puis posez une question à plusieurs volets :

```
Bonsoir, on voudrait venir à 6 vendredi soir, sinon samedi soir. Vous avez un plat végétarien pour enfant ?
```

Vérifiez vous-même :

- dans la trace, l'agent a-t-il appelé `bistrot_places_disponibles` pour vendredi **et** pour samedi ?
- dans `donnees/menu.csv`, quels plats sont à la fois végétariens et pour enfant ?

La bonne réponse : complet vendredi soir, seulement 2 places samedi soir, donc pas de table pour 6.
Côté menu, la mousse au chocolat et la glace (des desserts), mais pas de plat principal végétarien pour enfant.

Puis, **dans la même conversation**, appuyez sur **Tab** jusqu'à l'agent **relecteur** et écrivez :

```
Relis ce brouillon.
```

Le relecteur voit toute la conversation. Il vérifie le brouillon avec une liste de contrôle :

1. Répond-il à toutes les questions ?
2. Les faits sont-ils exacts ?
3. N'annonce-t-il rien qui n'a pas été fait ?
4. Fait-il 80 mots maximum, avec la signature ?

Il donne une **CRITIQUE** puis une **VERSION CORRIGÉE**.
Ouvrez `.opencode/agent/relecteur.md` : la liste de contrôle est écrite en français, en clair. Vous pouvez l'améliorer.

❓ La critique a-t-elle trouvé les vrais problèmes ? La version corrigée est-elle juste ?

### 3b. Un petit modèle a des limites

Olala est un petit modèle, rapide et économique. En test, sur cette question à plusieurs volets, il lui arrive :

- de **ne pas appeler l'outil** et d'annoncer une table libre vendredi ;
- de laisser passer l'erreur pendant la relecture.

Changez de modèle : tapez `/models`, choisissez **gpt-oss-120b**, puis refaites l'étape 3a (`/new`, la question, puis la relecture).
Chaque agent du lab est réglé sur Olala : après **Tab**, vérifiez le modèle affiché en bas de l'écran et choisissez à nouveau gpt-oss-120b si besoin.

❓ Le grand modèle appelle-t-il l'outil pour chaque jour ? S'il ne peut pas vérifier, demande-t-il une précision au lieu d'inventer ?
❓ Qu'est-ce qui compte le plus : la taille du modèle, la qualité des outils, ou les consignes ?

Revenez ensuite à Olala avec `/models`.

**À retenir** : la **réflexion** (un deuxième agent qui relit avec une liste précise) aide, mais elle ne remplace pas un modèle capable d'utiliser ses outils.
On choisit le modèle selon la tâche, puis on **mesure** : c'est la partie 4.

---

## Partie 4 : mesurer (15 min)

Quittez opencode (`/exit`) et lancez :

```bash
python3 evaluer.py
```

Le script pose 5 questions aux trois approches : modèle seul, agent avec outils, agent avec relecteur.
Un autre modèle, plus grand (gpt-oss-120b), sert de **juge** : il vérifie si chaque réponse donne le bon fait.
Comptez environ 5 minutes. Vous obtenez un tableau :

| approche | faits corrects | ≤ 80 mots | outils appelés | secondes |
|---|---|---|---|---|

Exemple de résultat obtenu en test avec Olala : modèle seul 1/5, agent 4/5, agent + relecteur 4 ou 5/5.
Vos chiffres varieront d'une exécution à l'autre.

Relancez avec le grand modèle pour les agents (le juge ne change pas) :

```bash
python3 evaluer.py gpt-oss-120b
```

❓ Qu'apporte chaque étape ? Que coûte-t-elle en temps et en appels ?

*Facultatif* : ouvrez `evaluer.py` et ajoutez votre propre test à la liste `TESTS` (un message et le fait attendu), puis relancez.

---

## Bilan (5 min)

| Notion | Où vous l'avez vue |
|---|---|
| Un modèle seul invente | Partie 1, agent `modele-seul` |
| Un agent utilise des outils dans une boucle | Partie 2, lignes Read et bistrot_places_disponibles |
| L'humain garde la main sur les actions | Partie 2, autorisation de `bistrot_reserver` |
| La relecture améliore la réponse | Partie 3, agent `relecteur` |
| On mesure avant de croire | Partie 4, `evaluer.py` |

Questions pour la discussion :

- Quelles tâches de votre métier pourraient suivre ce schéma : lire, vérifier avec un outil, faire relire, mesurer ?
- Quelles actions ne laisseriez-vous **jamais** faire sans accord humain ?
- Olala est un petit modèle. Ses erreurs justifient-elles un modèle plus gros, ou plutôt de meilleurs outils et une meilleure relecture ?

## Pour aller plus loin

- Ajoutez un autre modèle d'OVHcloud AI Endpoints dans la section `models` de `opencode.json`, puis comparez-le avec `evaluer.py <nom-du-modèle>`.
- Demandez à l'agent **bistrot** de planifier un dîner d'équipe :
  « Nous sommes 8 dont 2 végétariens. Quel soir de la semaine prochaine nous conseillez-vous, et quels plats ? »
  Observez combien de fois il appelle l'outil pour comparer les jours.
