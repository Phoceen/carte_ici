# =============================================================================
# CARTE DES BUREAUX
# =============================================================================
# Ce script crée une carte interactive de France avec les bureaux
# =============================================================================

import pandas as pd
import folium
from folium import FeatureGroup
import json

print("📦 Bibliothèques chargées avec succès !")

# Couleurs pour les bureaux (palette professionnelle)
COULEURS_BUREAUX = {
    'Nord-Est': '#8c2d04',      # Marron foncé
    'Nord-Ouest': '#0c2c84',    # Bleu marine
    'Centre': '#41ab5d',        # Vert moyen
    'Centre-Est': '#6a51a3',    # Violet moyen
    'Centre-Sud-Ouest': '#cc4c02', # Orange rougeâtre
    'Sud-Med': '#feb24c',       # Jaune orangé
    'Paris': '#2171b5',         # Bleu professionnel
}

DUREES = {
    '30': '30 minutes',
    '60': '1 heure',
    '90': '1h30', 
    '120': '2 heures'
}

STYLES = {
    '30':  {'opacite': 0.6, 'epaisseur': 3, 'tirets': None},
    '60':  {'opacite': 0.45, 'epaisseur': 2, 'tirets': '8, 4'},
    '90':  {'opacite': 0.3, 'epaisseur': 2, 'tirets': '10, 5'},
    '120': {'opacite': 0.15, 'epaisseur': 1.5, 'tirets': '15, 5'},
}

print("🎨 Couleurs et styles définis !")

# Charger les données des bureaux
df = pd.read_csv('stations_updated_coordinates.csv', sep=';')
df_bureaux = df[df['Type'] == 'Bureau'].copy()

print(f"🏢 {len(df_bureaux)} bureaux chargés !")

# Fonction pour charger les isochrones bureaux
def charger_isochrones_bureaux(duree):
    """Charge un fichier GeoJSON d'isochrones bureaux pour une durée donnée"""
    fichier = f'isochrones_{duree}min_bureaux.geojson'
    try:
        with open(fichier, 'r') as f:
            donnees = json.load(f)
        print(f"   ✅ Isochrones bureaux {duree}min chargés ({len(donnees['features'])} zones)")
        return donnees
    except FileNotFoundError:
        print(f"   ⚠️ Fichier {fichier} non trouvé")
        return {'type': 'FeatureCollection', 'features': []}

print("\n📂 Chargement des isochrones bureaux...")
isochrones_30 = charger_isochrones_bureaux('30')
isochrones_60 = charger_isochrones_bureaux('60')
isochrones_90 = charger_isochrones_bureaux('90')
isochrones_120 = charger_isochrones_bureaux('120')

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
groupe_bureaux = FeatureGroup(name='🏢 Bureaux', show=True)

# Fonction pour ajouter les isochrones bureaux
def ajouter_isochrones_bureaux(donnees_geojson, groupe, duree):
    """Ajoute les zones isochrones bureaux à un groupe de la carte"""
    style = STYLES[duree]
    
    for feature in donnees_geojson['features']:
        props = feature['properties']
        
        # Gérer les différentes structures
        if 'station_name' in props:
            nom_bureau = props['station_name']
            territoire = props.get('territoire', 'Inconnu')
        else:
            nom_bureau = props.get('station', 'Inconnue')
            # Trouver le territoire dans le CSV
            territoire = 'Inconnu'
            nom_bureau_clean = nom_bureau.replace('Bureau ', '')
            for _, bureau in df_bureaux.iterrows():
                if nom_bureau_clean.upper() in bureau['Nom_Station'].upper():
                    territoire = bureau['Territoire']
                    break
        
        couleur = COULEURS_BUREAUX.get(territoire, '#888888')
        texte_survol = f"{nom_bureau} - {DUREES[duree]}"
        
        geojson = folium.GeoJson(
            feature,
            style_function=lambda x, c=couleur, s=style: {
                'fillColor': c,
                'color': '#000000',  # Bordure noire pour les bureaux
                'weight': s['epaisseur'],
                'fillOpacity': s['opacite'],
                'dashArray': s['tirets']
            },
            highlight_function=lambda x, c=couleur: {
                'fillColor': c,
                'color': '#FF0000',
                'weight': 4,
                'fillOpacity': 0.8
            },
            tooltip=texte_survol
        )
        
        geojson.add_to(groupe)

print("\n🎯 Ajout des zones de couverture bureaux...")
ajouter_isochrones_bureaux(isochrones_120, groupe_120min, '120')
ajouter_isochrones_bureaux(isochrones_90, groupe_90min, '90')
ajouter_isochrones_bureaux(isochrones_60, groupe_60min, '60')
ajouter_isochrones_bureaux(isochrones_30, groupe_30min, '30')
print("   ✅ Zones de couverture bureaux ajoutées !")

# Ajouter les marqueurs des bureaux
print("\n🏢 Ajout des bureaux...")
for index, bureau in df_bureaux.iterrows():
    nom = bureau['Nom_Station']
    latitude = bureau['Latitude']
    longitude = bureau['Longitude']
    territoire = bureau['Territoire']
    
    couleur = COULEURS_BUREAUX.get(territoire, '#888888')
    
    popup_html = f"""
    <div style="width:200px; text-align:center;">
        <h4 style="color:{couleur}; margin:5px 0;">{nom}</h4>
        <p><b>Type:</b> Bureau</p>
        <p><b>Territoire:</b> {territoire}</p>
        <p><b>Directeur:</b> {bureau['Directeur.rice']}</p>
    </div>
    """
    
    texte_survol = f"<b>{nom}</b><br>{territoire} (Bureau)"
    
    # Marqueur avec icône de bureau
    folium.Marker(
        location=[latitude, longitude],
        popup=folium.Popup(popup_html, max_width=250),
        tooltip=texte_survol,
        icon=folium.Icon(color='black', icon='building', prefix='fa')
    ).add_to(groupe_bureaux)

print(f"   ✅ {len(df_bureaux)} bureaux ajoutés !")

# Ajouter les groupes à la carte
groupe_120min.add_to(carte)
groupe_90min.add_to(carte)
groupe_60min.add_to(carte)
groupe_30min.add_to(carte)
groupe_bureaux.add_to(carte)

# Contrôle des calques
folium.LayerControl(collapsed=False).add_to(carte)

# Légende pour bureaux
legende_html = '''
<div style="position: fixed; bottom: 20px; left: 20px; z-index: 1000; 
            background-color: white; padding: 15px; border-radius: 10px;
            border: 2px solid #ccc; font-size: 12px; box-shadow: 0 4px 8px rgba(0,0,0,0.2);">
    <h4 style="margin: 0 0 10px 0;">🏢 Légende Bureaux</h4>
    
    <b>Territoires :</b><br>
    <span style="color: #8c2d04;">●</span> Nord-Est &nbsp;
    <span style="color: #0c2c84;">●</span> Nord-Ouest<br>
    <span style="color: #41ab5d;">●</span> Centre &nbsp;
    <span style="color: #6a51a3;">●</span> Centre-Est<br>
    <span style="color: #cc4c02;">●</span> Centre-Sud-Ouest &nbsp;
    <span style="color: #feb24c;">●</span> Sud-Med<br>
    <span style="color: #2171b5;">●</span> Paris
</div>
'''
carte.get_root().html.add_child(folium.Element(legende_html))

# Titre
titre_html = '''
<div style="position: fixed; top: 10px; left: 50%; transform: translateX(-50%); z-index: 1000; 
            background: linear-gradient(135deg, #2171b5, #8c2d04); 
            color: white; padding: 12px 25px; border-radius: 25px;
            box-shadow: 0 4px 15px rgba(0,0,0,0.2); font-size: 16px; text-align: center;">
    <b>🏢 Carte des Bureaux</b>
</div>
'''
carte.get_root().html.add_child(folium.Element(titre_html))

# Sauvegarder
nom_fichier = 'carte_bureaux.html'
carte.save(nom_fichier)

print(f"\n" + "="*50)
print(f"✅ CARTE BUREAUX CRÉÉE AVEC SUCCÈS !")
print("="*50)
print(f"📁 Fichier : {nom_fichier}")
print(f"🏢 Bureaux : {len(df_bureaux)}")
print(f"🗺️ Zones : 30min, 1h, 1h30, 2h")
print(f"\n💡 Ouvrez le fichier {nom_fichier} dans votre navigateur !")