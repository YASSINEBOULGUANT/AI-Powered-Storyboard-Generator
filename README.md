# StoryGen Animation Studio

Application Streamlit pour générer des images de scènes d'animation et leur narration audio.
- Génération d'image en styles ghibli, pixar, anime, disney, cartoon.
- Narration via gTTS.
- Lecture séquentielle : pour une histoire complète, chaque image s'affiche puis passe à la suivante après la lecture audio.

## Prérequis
- Python 3.10+ recommandé.
- GPU CUDA optionnel (accélère Diffusers/Torch).
- Accès Internet pour gTTS et le téléchargement initial des modèles.

## Installation
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

## Configuration
1) Copier `.env.example` vers `.env`.
2) Ajuster si nécessaire :
   - `TEXT_MODEL_ID`, `TEXT_MODEL_FALLBACK`
   - `IMAGE_MODEL_*` et `DEFAULT_IMAGE_MODEL`
   - `TEMP_DIR`
   - `ENABLE_SAFETY_CHECKER` (`true`/`false`)

## Lancer l'application
```bash
source .venv/bin/activate
streamlit run app.py
# Ouvrir http://localhost:8501
```

## Utilisation
- **Image unique** : saisir la scène → (option) “Corriger la scene avec le LLM” → “Generate Animation Frame” → image + téléchargement.
- **Histoire complète** :
  1) Pitch + nombre de scènes → “Decouper l'histoire en scenes”.
  2) “Generer le storyboard complet” : affine le texte, génère l'image, synthétise la voix pour chaque scène.
  3) “Lancer la lecture sequentielle” : affiche chaque image, lit l'audio, puis passe à la suivante (désactiver “Lecture automatique” pour avancer manuellement).
- **Audio** : “Generate Character Voice” lit la scène courante.
- Barre latérale : info CPU/GPU, bouton “Clear Memory”.

## Notes techniques
- Les modèles Diffusers/Transformers sont volumineux au premier lancement.
- La durée de lecture est estimée via le nombre de mots (~2.5 mots/s) pour rythmer la lecture séquentielle.
- Styles préconfigurés modifiables via `.env`.

## Dépannage
- Pas de GPU : l'app bascule en CPU (plus lent).
- gTTS échoue : vérifier la connexion Internet.
- Nettoyage mémoire : bouton “Clear Memory”.

## Bonnes pratiques GitHub
- Ne pas commiter `.env`, `.venv/`, `temp/` (déjà exclus via `.gitignore`).
- Garder `.env.example` à jour.
- En cas de nouvelles dépendances : `pip freeze > requirements.txt`, puis tester `streamlit run app.py` avant push.
