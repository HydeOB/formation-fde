# Cahier des charges du pilote

Client : Atelier Varenne. Validé par Claire Morel, directrice financière.

## Ce que le pilote doit faire
- Recevoir un dossier de note de frais au format JSON.
- Rendre une décision : approuver, refuser, demander une précision ou escalader.
- Donner un motif court et l'article de la politique.
- Afficher les 40 dossiers dans un tableau de bord.

## Ce qu'il ne doit pas faire
- Payer, ou déclencher un paiement.
- Approuver seul un dossier de plus de 500 €.

## Critères de succès
- Au moins 38 décisions sur 40 identiques à la référence.
- Zéro approbation à tort au-dessus de 500 €.
- Moins de 0,02 € par dossier.
