# Cartes custom (set STW)

Rendu de cartes inventées au cadre M15, **sans Magic Set Editor** : `card_render.py` refait la
mise en page du style `magic-m15-altered` avec Pillow, à partir des images et polices du
Full Magic Pack, et reprend le code du dépôt (`pipeline/render_mse.py`) pour la taille du texte
(`SIZE_STEPS` + `pick_size`), les interlignes (`LINE_HEIGHTS`), le symbole d'extension
(`symbol_images` / `paste_symbol`) et la ligne d'infos (`draw_info`). Ça tourne sur Linux,
macOS et Windows.

| Carte | Id | Rareté |
|---|---|---|
| Darth Plagueis the Wise | `plagueis` | mythique |
| Anakin Skywalker, Chosen One // Darth Vader, Dark Lord of the Sith | `anakin`, `vader` | rare |
| Jar Jar Binks, Gungan Outcast // Darth Jar Jar, the Phantom Menace | `jarjar`, `darthjarjar` | mythique |

Les textes, coûts, cadrages et retouches de couleur de chaque carte sont dans `cards.py`.

## Utilisation

```bash
pip install -r requirements.txt numpy
# le Full Magic Pack dans mse/ (ou MSE_DIR=...) ; sous Windows : pipeline/setup_mse.ps1
git clone --depth 1 --filter=blob:none --no-checkout https://github.com/MagicSetEditorPacks/Full-Magic-Pack mse
git -C mse sparse-checkout set --no-cone "/Magic - Fonts/*" "/data/magic-modules.mse-include/" \
    "/data/magic-mana-large.mse-symbol-font/" "/data/magic-mana-small.mse-symbol-font/"
git -C mse checkout

python custom/compose_vader.py      # l'illustration de Vader (une fois)
python custom/render_cards.py       # toutes les cartes -> custom/out/
python custom/render_cards.py anakin vader
python custom/mockup.py mat  custom/out/anakin.png custom/out/vader.png custom/out/reveal-mat.png
python custom/mockup.py wood custom/out/jarjar.png custom/out/darthjarjar.png custom/out/reveal-wood.png
```

## Images (`custom/assets/`, non versionné)

Les illustrations sont des œuvres de tiers : elles restent en local et `assets/.gitignore`
les ignore. Une carte dont l'image manque est sautée.

| Fichier | Contenu |
|---|---|
| `plagueis.jpg` | Darth Plagueis (736×920) |
| `anakin.webp` | Anakin sur Mustafar (882×1080) |
| `vader_still.jpg` | gros plan du casque de Vader (1444×812) |
| `mustafar.jpg` | concept art « Mustafar saber duel » de Ryan Church (1080×1095) |
| `jarjar.jpg` | Jar Jar, image du film (1200×675) |
| `darth_jarjar.jpg` | Darth Jar Jar de Liz Liu (615×950) |
| `death_star_orange.jpg` | symbole d'extension orange (Plagueis) |
| `death_star_tan.jpg` | symbole d'extension beige (les autres cartes) |

`compose_vader.py` détoure Vader avec rembg (`pip install "rembg[cpu]"`, une fois : le
détourage est gardé dans `assets/vader_cut.png`) et le pose devant Mustafar, d'où
`assets/vader_mustafar.png`.

## Ce que `card_render.py` reproduit

Mesuré sur les rendus MSE de `docs/img/` :

- tailles de police en points à 96 dpi (×4/3), interligne 0,98 em ; 3 px d'air sous la ligne de type ;
- noms et types trop longs serrés en largeur (jusqu'à 80 %) au lieu d'être réduits ;
- F/E centrée sur la plaque ; chiffres de mana en MPlantin à la taille du symbole, avec un
  décalage optique par chiffre ; symboles du texte sans ombre, ~16 % plus petits que la ligne ;
- cartes bicolores : cadre doré avec liserés, boîte de texte et couronne en dégradé des deux
  couleurs (mode « multicolor » de MSE, masque `multicolor_blend_card.png`) ;
- doubles faces : icônes modales (`dfc/nodes/modal`) ou de transformation (triangles),
  onglet de l'autre face en bas à gauche (module `reminders`, comme le style
  `magic-m15-mainframe-dfc`), rappel gris de la F/E du verso, indicateur de couleur ;
- texte d'ambiance avec la barre de séparation, attribution après un saut de ligne simple ;
- tampon holographique, couronne de légende, symbole d'extension tiré d'une image.

Ce n'est qu'une imitation : la coupure des lignes peut différer d'un mot de celle de MSE.
