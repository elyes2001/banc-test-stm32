# Banc de test STM32F407 (simulation Renode)
Prérequis : arm-none-eabi-gcc, make, Renode, Python 3, `pip install pyserial`.

1. `make`
2. Dans Renode : `include @banc.resc` (lancé depuis ce dossier)
3. `python test_banc.py`
4. Ouvrir `tableau.html` et `rapport.csv`

Limites : les valeurs ADC sont simulées par le firmware ; le temps de réponse
mesuré en simulation inclut le PC et ne représente pas la carte réelle.
