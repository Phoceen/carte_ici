# =============================================================================
# CARTE DES STATIONS RER
# =============================================================================
# Ce script crée une carte interactive de France avec les stations RER
# =============================================================================

import pandas as pd
import folium
from folium import FeatureGroup
import json

print("📦 Bibliothèques chargées avec succès !")

# Couleurs pour les zones RER (palette différente des ICI)
COULEURS_RER = {
    'Nord-Est': '#d73027',      # Rouge foncé
    'Nord-Ouest': '#1a9850',    # Vert foncé  
    'Centre': '#313695',        # Bleu foncé
    'Centre-Est': '#762a83',    # Violet foncé
    'Centre-Sud-Ouest': '#e08214', # Orange foncé
    'Sud-Med': '#fdb863',       # Orange clair
    'Paris': '#5e4fa2',         # Violet-bleu
}

DUREES = {
    '30': '30 minutes',
    '60': '1 heure', 
    '90': '1h30',
    '120': '2 heures'
}

STYLES = {
    '30':  {'opacite': 0.5, 'epaisseur': 2, 'tirets': None},
    '60':  {'opacite': 0.35, 'epaisseur': 1.5, 'tirets': '8, 4'},
    '90':  {'opacite': 0.2, 'epaisseur': 1.5, 'tirets': '10, 5'},
    '120': {'opacite': 0.1, 'epaisseur': 1, 'tirets': '15, 5'},
}

print("🎨 Couleurs et styles définis !")

# Charger les données des stations
df = pd.read_csv('stations_updated_coordinates.csv', sep=';')
df_rer = df[df['Type'] == 'RER'].copy()

print(f"📍 {len(df_rer)} stations RER chargées !")

# Fonction pour charger les isochrones RER
def charger_isochrones_rer(duree):
    """Charge un fichier GeoJSON d'isochrones RER pour une durée donnée"""
    fichier = f'isochrones_{duree}min_rer.geojson'
    try:
        with open(fichier, 'r') as f:
            donnees = json.load(f)
        print(f"   ✅ Isochrones RER {duree}min chargés ({len(donnees['features'])} zones)")
        return donnees
    except FileNotFoundError:
        print(f"   ⚠️ Fichier {fichier} non trouvé")
        return {'type': 'FeatureCollection', 'features': []}

print("\n📂 Chargement des isochrones RER...")
isochrones_30 = charger_isochrones_rer('30')
isochrones_60 = charger_isochrones_rer('60')
isochrones_90 = charger_isochrones_rer('90')
isochrones_120 = charger_isochrones_rer('120')

# Créer la carte
carte = folium.Map(
    location=[46.6, 2.5],
    zoom_start=6,
    tiles='cartodbpositron'
)

print("\n🗺️ Carte de base créée !")

# Créer les groupes de calques
groupe_120min = FeatureGroup(name='🟡 Zones 2h', show=False)
groupe_90min = FeatureGroup(name='🟠 Zones 1h30', show=False)
groupe_60min = FeatureGroup(name='🔵 Zones 1h', show=True)
groupe_30min = FeatureGroup(name='🟢 Zones 30min', show=True)
groupe_stations = FeatureGroup(name='🚉 Stations RER', show=True)

# Fonction pour ajouter les isochrones RER
def ajouter_isochrones_rer(donnees_geojson, groupe, duree):
    """Ajoute les zones isochrones RER à un groupe de la carte"""
    style = STYLES[duree]
    
    for feature in donnees_geojson['features']:
        props = feature['properties']
        
        # Gérer les différentes structures
        if 'station_name' in props:
            nom_station = props['station_name']
            territoire = props.get('territoire', 'Inconnu')
        else:
            nom_station = props.get('station', 'Inconnue')
            # Trouver le territoire dans le CSV
            territoire = 'Inconnu'
            nom_rer_clean = nom_station.replace('RER ', '')
            for _, station in df_rer.iterrows():
                if nom_rer_clean.upper() in station['Nom_Station'].upper():
                    territoire = station['Territoire']
                    break
        
        couleur = COULEURS_RER.get(territoire, '#888888')
        texte_survol = f"{nom_station} - {DUREES[duree]}"
        
        geojson = folium.GeoJson(
            feature,
            style_function=lambda x, c=couleur, s=style: {
                'fillColor': c,
                'color': '#333333',
                'weight': s['epaisseur'],
                'fillOpacity': s['opacite'],
                'dashArray': s['tirets']
            },
            highlight_function=lambda x, c=couleur: {
                'fillColor': c,
                'color': '#FF0000',
                'weight': 4,
                'fillOpacity': 0.7
            },
            tooltip=texte_survol
        )
        
        geojson.add_to(groupe)

print("\n🎯 Ajout des zones de couverture RER...")
ajouter_isochrones_rer(isochrones_120, groupe_120min, '120')
ajouter_isochrones_rer(isochrones_90, groupe_90min, '90')
ajouter_isochrones_rer(isochrones_60, groupe_60min, '60')
ajouter_isochrones_rer(isochrones_30, groupe_30min, '30')
print("   ✅ Zones de couverture RER ajoutées !")

# Ajouter les marqueurs des stations RER
print("\n🚉 Ajout des stations RER...")
for index, station in df_rer.iterrows():
    nom = station['Nom_Station']
    latitude = station['Latitude']
    longitude = station['Longitude']
    territoire = station['Territoire']
    
    couleur = COULEURS_RER.get(territoire, '#888888')
    
    popup_html = f"""
    <div style="width:200px; text-align:center;">
        <h4 style="color:{couleur}; margin:5px 0;">{nom}</h4>
        <p><b>Type:</b> RER</p>
        <p><b>Territoire:</b> {territoire}</p>
        <p><b>Directeur:</b> {station['Directeur.rice']}</p>
    </div>
    """
    
    texte_survol = f"<b>{nom}</b><br>{territoire} (RER)"
    
    # Marqueur avec forme carrée pour les RER
    folium.Marker(
        location=[latitude, longitude],
        popup=folium.Popup(popup_html, max_width=250),
        tooltip=texte_survol,
        icon=folium.Icon(color='orange', icon='train', prefix='fa')
    ).add_to(groupe_stations)

print(f"   ✅ {len(df_rer)} stations RER ajoutées !")

# Ajouter les groupes à la carte
groupe_120min.add_to(carte)
groupe_90min.add_to(carte)
groupe_60min.add_to(carte)
groupe_30min.add_to(carte)
groupe_stations.add_to(carte)

# Contrôle des calques
folium.LayerControl(collapsed=False).add_to(carte)

# Légende pour RER
legende_html = '''
<div style="position: fixed; bottom: 20px; left: 20px; z-index: 1000; 
            background-color: white; padding: 15px; border-radius: 10px;
            border: 2px solid #ccc; font-size: 12px; box-shadow: 0 4px 8px rgba(0,0,0,0.2);">
    <h4 style="margin: 0 0 10px 0;">🚉 Légende RER</h4>
    
    <b>Territoires :</b><br>
    <span style="color: #d73027;">●</span> Nord-Est &nbsp;
    <span style="color: #1a9850;">●</span> Nord-Ouest<br>
    <span style="color: #313695;">●</span> Centre &nbsp;
    <span style="color: #762a83;">●</span> Centre-Est<br>
    <span style="color: #e08214;">●</span> Centre-Sud-Ouest &nbsp;
    <span style="color: #fdb863;">●</span> Sud-Med<br>
    <span style="color: #5e4fa2;">●</span> Paris
</div>
'''
carte.get_root().html.add_child(folium.Element(legende_html))

# Titre
titre_html = '''
<div style="position: fixed; top: 10px; left: 50%; transform: translateX(-50%); z-index: 1000; 
            background: linear-gradient(135deg, #e08214, #d73027); 
            color: white; padding: 12px 25px; border-radius: 25px;
            box-shadow: 0 4px 15px rgba(0,0,0,0.2); font-size: 16px; text-align: center;">
    <b>🚉 Carte des Stations RER</b>
</div>
'''
carte.get_root().html.add_child(folium.Element(titre_html))

# Sauvegarder
nom_fichier = 'carte_rer.html'
carte.save(nom_fichier)

print(f"\n" + "="*50)
print(f"✅ CARTE RER CRÉÉE AVEC SUCCÈS !")
print("="*50)
print(f"📁 Fichier : {nom_fichier}")
print(f"🚉 Stations RER : {len(df_rer)}")
print(f"🗺️ Zones : 30min, 1h, 1h30, 2h")
print(f"\n💡 Ouvrez le fichier {nom_fichier} dans votre navigateur !")