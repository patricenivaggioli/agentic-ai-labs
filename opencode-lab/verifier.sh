#!/usr/bin/env bash
# Vérifie (et installe si besoin) tout ce qu'il faut pour le lab. Lancement : bash verifier.sh
cd "$(dirname "$0")"
OK="✅"; KO="❌"; erreurs=0

echo "1/5 Python 3"
if command -v python3 >/dev/null; then echo "  $OK $(python3 --version)"; else echo "  $KO python3 absent (macOS : xcode-select --install ; Linux : sudo apt install python3)"; erreurs=1; fi

echo "2/5 opencode"
if ! command -v opencode >/dev/null; then
  echo "  opencode absent : installation…"
  curl -fsSL https://opencode.ai/install | bash
  export PATH="$HOME/.opencode/bin:$PATH"
fi
if command -v opencode >/dev/null; then
  version=$(opencode --version 2>/dev/null | grep -oE "[0-9]+\.[0-9]+\.[0-9]+" | head -1)
  echo "  $OK opencode $version"
  majeur=${version%%.*}; mineur=$(echo "$version" | cut -d. -f2)
  if [ "$majeur" = "2" ] && [ "$mineur" -lt 5 ]; then
    echo "  ⚠️  opencode 2 antérieur à 2.5 : les outils du Bistrot n'y sont pas visibles. Lancez : opencode upgrade"; erreurs=1
  fi
else echo "  $KO installation impossible : essayez « npm install -g opencode-ai » puis ouvrez un nouveau terminal"; erreurs=1; fi

echo "3/5 Jeton OVH"
if [ -n "$OVH_AI_ENDPOINTS_ACCESS_TOKEN" ]; then echo "  $OK variable OVH_AI_ENDPOINTS_ACCESS_TOKEN définie"
else
  echo "  $KO variable absente. Ajoutez la ligne suivante à ~/.zshrc (macOS) ou ~/.bashrc (Linux), puis ouvrez un nouveau terminal :"
  echo "     export OVH_AI_ENDPOINTS_ACCESS_TOKEN=\"le-jeton-donné-par-le-formateur\""
  exit 1
fi

echo "4/5 Accès au modèle Olala"
code=$(curl -s -o /tmp/olala-test.json -w "%{http_code}" https://oai.endpoints.kepler.ai.cloud.ovh.net/v1/chat/completions \
  -H "Authorization: Bearer $OVH_AI_ENDPOINTS_ACCESS_TOKEN" -H "Content-Type: application/json" \
  -d '{"model":"Olala-v1.0-mini-7A1B","max_tokens":200,"messages":[{"role":"user","content":"Dis bonjour."}]}')
if [ "$code" = "200" ]; then echo "  $OK le modèle répond"; else echo "  $KO erreur HTTP $code : $(head -c 300 /tmp/olala-test.json)"; erreurs=1; fi
rm -f /tmp/olala-test.json

echo "5/5 Test de l'agent bistrot et de son outil (environ 20 secondes)"
reponse=$(opencode run --agent bistrot "Il reste de la place mercredi à 12h30 pour 3 personnes ?" 2>&1 | tail -6)
echo "$reponse" | sed 's/^/     /'
if echo "$reponse" | grep -q "bistrot_places_disponibles" && ! echo "$reponse" | grep -qiE "No tool named|failed"; then echo "  $OK l'agent bistrot utilise son outil"
else echo "  $KO l'agent n'a pas utilisé l'outil bistrot_places_disponibles : vérifiez que vous êtes dans le dossier opencode-lab, puis montrez ce message au formateur"; erreurs=1; fi

[ $erreurs = 0 ] && echo -e "\nTout est prêt. Lancez : opencode" || { echo -e "\nCorrigez les points $KO puis relancez bash verifier.sh"; exit 1; }
