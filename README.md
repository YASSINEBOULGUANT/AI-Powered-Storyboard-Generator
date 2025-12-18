# StoryGen Animation Studio

Application Streamlit pour générer des scènes d'animation (images) et leur narration audio. Deux modes :
- **Image unique** : améliore une description, génère l'image correspondante.
- **Histoire complète** : découpe le pitch en scènes, génère chaque image et lit la narration scène par scène de façon séquentielle (chaque image s'affiche puis disparaît après sa lecture).

## Prérequis
- Python 3.10+ recommandé.
- (Optionnel) GPU CUDA pour accélérer Diffusers / Torch.
- Accès Internet pour `gTTS` et le téléchargement initial des modèles.

## Installation rapide
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

## Configuration
- Copie `.env.example` vers `.env` et adapte si besoin :
  - `TEXT_MODEL_ID`, `TEXT_MODEL_FALLBACK`
  - `IMAGE_MODEL_*` (ids diffusers)
  - `DEFAULT_IMAGE_MODEL`
  - `TEMP_DIR`
  - `ENABLE_SAFETY_CHECKER` (`true`/`false`)

## Lancer l'appli
```bash
source .venv/bin/activate
streamlit run app.py
# Ouvre le navigateur sur http://localhost:8501
```

## Usage
- **Image unique** : écris la scène → (option) “Corriger la scene avec le LLM” → “Generate Animation Frame” → image affichée + bouton de téléchargement.
- **Histoire complète** :
  1) Écris le pitch → choisis le nombre de scènes → “Decouper l'histoire en scenes”.
  2) “Generer le storyboard complet” : pour chaque scène, le texte est affiné, l'image est générée et la voix est synthétisée.
  3) “Lancer la lecture sequentielle” : lecture automatique scène par scène. L'image et sa narration s'affichent, puis passent à la suivante. Décoche “Lecture automatique” si tu veux avancer manuellement (relance le bouton pour passer à la scène suivante).
- **Audio** : bouton “Generate Character Voice” lit la scène courante (Image unique ou scène sélectionnée).
- Barre latérale : info CPU/GPU, bouton “Clear Memory”.

## Notes techniques
- Les modèles Diffusers/Transformers peuvent être volumineux au premier lancement.
- L'estimation de durée audio pour la lecture séquentielle est basée sur le nombre de mots (~2.5 mots/s).
- Les images sont générées via Stable Diffusion (`diffusers`), avec quelques styles préconfigurés (ghibli, pixar, anime, disney, cartoon) et un modificateur additionnel optionnel.

## Dépannage
- Si CUDA n'est pas détecté, l'app passe en mode CPU (plus lent).
- Si gTTS échoue : vérifier la connexion Internet.
- Nettoyage mémoire : bouton “Clear Memory” (libère le cache GPU/CPU).

## Git / publication
- Ne commite pas `.env`, `.venv/`, `temp/` (déjà exclus via `.gitignore`).
- Garde `.env.example` à jour pour documenter les variables.
- Avant push : `pip freeze > requirements.txt` si tu as ajouté des dépendances, puis `streamlit run app.py` pour vérifier.
