# Séparation des Isochrones par Type

## 📁 Structure des Fichiers

### Fichiers d'Isochrones Séparés

#### Stations ICI
- `isochrones_30min_stations_ici_only.geojson` (44 zones)
- `isochrones_60min_stations_ici_only.geojson` (44 zones)
- `isochrones_90min_stations_ici_only.geojson` (739 zones)
- `isochrones_120min_stations_ici_only.geojson` (1153 zones)

#### Stations RER
- `isochrones_30min_rer.geojson` (30 zones)
- `isochrones_60min_rer.geojson` (30 zones) 
- `isochrones_90min_rer.geojson` (544 zones)
- `isochrones_120min_rer.geojson` (742 zones)

#### Bureaux
- `isochrones_30min_bureaux.geojson` (3 zones)
- `isochrones_60min_bureaux.geojson` (3 zones)
- `isochrones_90min_bureaux.geojson` (3 zones)
- `isochrones_120min_bureaux.geojson` (3 zones)

### Scripts de Cartes

#### Scripts Spécialisés
- `carte_stations_ici.py` → `carte_stations_ici.html` (44 stations ICI)
- `create_map_rer.py` → `carte_rer.html` (30 stations RER)
- `create_map_bureaux.py` → `carte_bureaux.html` (3 bureaux)

#### Script Utilitaire
- `separer_isochrones.py` : Script pour séparer les fichiers mixtes

### Fichiers Originaux (Conservés)
- `isochrones_30min_stations.geojson` (fichier mixte original)
- `isochrones_60min_stations.geojson` (fichier mixte original)
- `isochrones_90min_stations.geojson` (fichier mixte original)
- `isochrones_120min_stations.geojson` (fichier mixte original)

## 🔄 Processus de Séparation

Le script `separer_isochrones.py` identifie automatiquement les types selon les préfixes :
- **ICI** : Nom commence par "ici "
- **RER** : Nom commence par "RER "
- **Bureau** : Nom commence par "Bureau "

## 🎨 Différenciation Visuelle

### Stations ICI
- Couleurs vives et distinctes
- Marqueurs circulaires colorés
- Icônes de localisation standard

### Stations RER
- Palette de couleurs plus foncées
- Marqueurs avec icône de train
- Couleur orange pour distinction

### Bureaux
- Palette professionnelle (tons marron/bleu)
- Marqueurs avec icône de bâtiment
- Couleur noire pour distinction

## 📊 Statistiques

| Type | Stations | 30min | 60min | 90min | 120min |
|------|----------|-------|-------|-------|--------|
| ICI | 44 | 44 | 44 | 739 | 1153 |
| RER | 30 | 30 | 30 | 544 | 742 |
| Bureau | 3 | 3 | 3 | 3 | 3 |

*Note : La différence entre le nombre de stations et le nombre d'isochrones 90min/120min s'explique par la granularité plus fine des zones de couverture pour ces durées.*

## 🚀 Utilisation

1. **Cartes individuelles** : Exécuter directement les scripts spécialisés
2. **Séparation de nouveaux fichiers** : Utiliser `separer_isochrones.py`
3. **Cartes combinées** : Utiliser les fichiers originaux mixtes

## ✅ Avantages de la Séparation

- ✅ **Performance** : Chargement plus rapide avec moins de données
- ✅ **Clarté** : Visualisation ciblée par type
- ✅ **Maintenance** : Fichiers plus faciles à gérer
- ✅ **Flexibilité** : Possibilité de cartes combinées ou séparées