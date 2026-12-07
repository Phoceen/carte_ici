#!/usr/bin/env python3
# =============================================================================
# SCRIPT DE SÉPARATION DES ISOCHRONES PAR TYPE
# =============================================================================
# Ce script sépare les isochrones mélangés en fichiers distincts selon le type:
# - Stations ICI → isochrones_XXmin_stations.geojson
# - RER → isochrones_XXmin_rer.geojson  
# - Bureaux → isochrones_XXmin_bureaux.geojson
# =============================================================================

import json
import os
from pathlib import Path

def separer_isochrones_par_type(duree_minutes):
    """
    Sépare les isochrones d'une durée donnée par type de station
    
    Args:
        duree_minutes (int): Durée en minutes (30, 60, 90, 120)
    """
    fichier_source = f'isochrones_{duree_minutes}min_stations.geojson'
    
    if not os.path.exists(fichier_source):
        print(f"❌ Fichier {fichier_source} non trouvé")
        return
    
    print(f"\n📂 Traitement du fichier {fichier_source}...")
    
    # Charger le fichier source
    with open(fichier_source, 'r', encoding='utf-8') as f:
        donnees = json.load(f)
    
    # Préparer les collections par type
    isochrones_ici = {
        'type': 'FeatureCollection',
        'features': []
    }
    
    isochrones_rer = {
        'type': 'FeatureCollection', 
        'features': []
    }
    
    isochrones_bureaux = {
        'type': 'FeatureCollection',
        'features': []
    }
    
    # Compteurs pour les statistiques
    compteur_ici = 0
    compteur_rer = 0
    compteur_bureaux = 0
    compteur_autres = 0
    
    # Parcourir toutes les features et les classer
    for feature in donnees['features']:
        props = feature['properties']
        
        # Récupérer le nom de la station selon la structure
        if 'station_name' in props:
            nom_station = props['station_name']
        elif 'station' in props:
            nom_station = props['station']
        else:
            print(f"⚠️ Station sans nom trouvée: {props}")
            compteur_autres += 1
            continue
            
        # Classer selon le préfixe
        if nom_station.lower().startswith('ici '):
            isochrones_ici['features'].append(feature)
            compteur_ici += 1
        elif nom_station.startswith('RER '):
            isochrones_rer['features'].append(feature)
            compteur_rer += 1
        elif nom_station.startswith('Bureau '):
            isochrones_bureaux['features'].append(feature)
            compteur_bureaux += 1
        else:
            print(f"⚠️ Type non reconnu pour: {nom_station}")
            compteur_autres += 1
    
    # Sauvegarder les fichiers séparés
    fichiers_crees = []
    
    if compteur_ici > 0:
        fichier_ici = f'isochrones_{duree_minutes}min_stations_ici_only.geojson'
        with open(fichier_ici, 'w', encoding='utf-8') as f:
            json.dump(isochrones_ici, f, ensure_ascii=False, indent=2)
        fichiers_crees.append(fichier_ici)
        print(f"   ✅ {compteur_ici} isochrones ICI → {fichier_ici}")
    
    if compteur_rer > 0:
        fichier_rer = f'isochrones_{duree_minutes}min_rer.geojson'
        with open(fichier_rer, 'w', encoding='utf-8') as f:
            json.dump(isochrones_rer, f, ensure_ascii=False, indent=2)
        fichiers_crees.append(fichier_rer)
        print(f"   ✅ {compteur_rer} isochrones RER → {fichier_rer}")
    
    if compteur_bureaux > 0:
        fichier_bureaux = f'isochrones_{duree_minutes}min_bureaux.geojson'
        with open(fichier_bureaux, 'w', encoding='utf-8') as f:
            json.dump(isochrones_bureaux, f, ensure_ascii=False, indent=2)
        fichiers_crees.append(fichier_bureaux)
        print(f"   ✅ {compteur_bureaux} isochrones Bureaux → {fichier_bureaux}")
    
    if compteur_autres > 0:
        print(f"   ⚠️ {compteur_autres} isochrones non classés")
    
    return fichiers_crees

def main():
    """Fonction principale"""
    print("🔄 SÉPARATION DES ISOCHRONES PAR TYPE")
    print("=" * 50)
    
    # Vérifier le répertoire de travail
    if not os.path.exists('stations_updated_coordinates.csv'):
        print("❌ Erreur: Ce script doit être exécuté dans le dossier Clean_data")
        return
    
    durees = [30, 60, 90, 120]
    tous_fichiers_crees = []
    
    for duree in durees:
        fichiers_crees = separer_isochrones_par_type(duree)
        tous_fichiers_crees.extend(fichiers_crees)
    
    print("\n" + "=" * 50)
    print("✅ SÉPARATION TERMINÉE !")
    print("=" * 50)
    print(f"📁 {len(tous_fichiers_crees)} nouveaux fichiers créés :")
    for fichier in tous_fichiers_crees:
        print(f"   - {fichier}")
    
    print("\n💡 Les fichiers originaux ont été conservés.")
    print("💡 Vous pouvez maintenant utiliser les fichiers séparés dans vos cartes !")

if __name__ == "__main__":
    main()