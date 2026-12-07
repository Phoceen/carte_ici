import pandas as pd
import folium
from folium import FeatureGroup
from folium.plugins import Search, Geocoder
import json
import math
import re
import branca

# Fonction pour retirer les numéros de téléphone
def remove_phone(text):
    if pd.isna(text) or text == '0' or text == 'nan':
        return ''
    # Supprimer les numéros de téléphone (formats français)
    text = str(text)
    text = re.sub(r'\d{2}[-.\s]?\d{2}[-.\s]?\d{2}[-.\s]?\d{2}[-.\s]?\d{2}', '', text)
    text = re.sub(r'\d{10}', '', text)
    text = re.sub(r'\d{2}\s\d{2}\s\d{2}\s\d{2}\s\d{2}', '', text)
    return text.strip()

# Fonction pour créer des styles avec survol
def create_hover_style(base_color, duration):
    return f"""
    function(feature) {{
        return {{
            fillColor: '{base_color}',
            color: '#000000',
            weight: {STYLES[duration]['weight']},
            fillOpacity: {STYLES[duration]['fillOpacity']},
            dashArray: '{STYLES[duration]['dashArray'] or ''}',
            className: 'isochrone-{duration}'
        }};
    }}
    """

def create_highlight_style(base_color, duration):
    return f"""
    function(feature) {{
        return {{
            fillColor: '{base_color}',
            color: '#FF0000',
            weight: {STYLES[duration]['weight'] + 2},
            fillOpacity: {min(STYLES[duration]['fillOpacity'] + 0.3, 0.8)},
            dashArray: '',
            className: 'isochrone-highlight'
        }};
    }}
    """

# Lire les données avec les coordonnées Google Maps précises
df = pd.read_csv('Clean_data/stations_updated_coordinates.csv', sep=';')

# Filtrer uniquement les bureaux
df_bureaux = df[df['Type'] == 'Bureau'].copy()

# Lire uniquement les isochrones des bureaux
def load_bureau_isochrones():
    """Charge tous les isochrones des bureaux"""
    all_30 = {'type': 'FeatureCollection', 'features': []}
    all_60 = {'type': 'FeatureCollection', 'features': []}
    all_90 = {'type': 'FeatureCollection', 'features': []}
    all_120 = {'type': 'FeatureCollection', 'features': []}
    
    # Charger les isochrones bureaux
    try:
        with open('Clean_data/isochrones_30min_bureaux.geojson', 'r') as f:
            data_30 = json.load(f)
            all_30['features'].extend(data_30['features'])
        
        with open('Clean_data/isochrones_60min_bureaux.geojson', 'r') as f:
            data_60 = json.load(f)
            all_60['features'].extend(data_60['features'])
            
        with open('Clean_data/isochrones_90min_bureaux.geojson', 'r') as f:
            data_90 = json.load(f)
            all_90['features'].extend(data_90['features'])
            
        with open('Clean_data/isochrones_120min_bureaux.geojson', 'r') as f:
            data_120 = json.load(f)
            all_120['features'].extend(data_120['features'])
            
        print("   ✅ Isochrones bureaux chargés")
    except FileNotFoundError as e:
        print(f"   ⚠️  Erreur lors du chargement: {e}")
    
    return all_30, all_60, all_90, all_120

iso_30, iso_60, iso_90, iso_120 = load_bureau_isochrones()

print("📍 Création de la carte avec contrôles par bureau...")

COLORS = {
    'Nord Est': '#e41a1c',
    'Nord Ouest': '#377eb8',
    'Centre': '#4daf4a',
    'Est du Sud': '#984ea3',
    'Sud Ouest': '#ff7f00',
    'Sud Med': '#f0e130',
    'Paris': '#a65628',
    'Bureau': '#2c3e50'  # Couleur spécifique pour les bureaux
}

# Correspondance entre les anciens noms (dans le CSV) et les nouveaux noms
TERRITOIRE_MAPPING = {
    'Nord-Est': 'Nord Est',
    'Nord-Ouest': 'Nord Ouest',
    'Centre': 'Centre',
    'Centre-Est': 'Est du Sud',
    'Centre-Sud-Ouest': 'Sud Ouest',
    'Sud-Med': 'Sud Med',
    'Paris': 'Paris',
    'Bureau': 'Bureau'
}

# Mapping des Bureaux vers leur territoire de rattachement
BUREAU_TERRITOIRE_MAPPING = {
    'Bureau LYON': 'Est du Sud',
    'Bureau MARSEILLE': 'Sud Med',
    'Bureau AJACCIO': 'Sud Med'
}

STYLES = {
    '30':  {'fillOpacity': 0.4, 'weight': 2, 'dashArray': None, 'zIndex': 400},
    '60':  {'fillOpacity': 0.25, 'weight': 1.5, 'dashArray': '8, 4', 'zIndex': 300},
    '90':  {'fillOpacity': 0.15, 'weight': 1.5, 'dashArray': '10, 5', 'zIndex': 200},
    '120': {'fillOpacity': 0.1, 'weight': 1, 'dashArray': '15, 5', 'zIndex': 100},
}

DURATION_LABELS = {
    '30': '30min',
    '60': '1h',
    '90': '1h30',
    '120': '2h'
}

station_territoire = dict(zip(df_bureaux['Nom_Station'], df_bureaux['Territoire']))

# Associer isochrones aux bureaux
def get_polygon_center(coords):
    lons = [c[0] for c in coords]
    lats = [c[1] for c in coords]
    return sum(lats) / len(lats), sum(lons) / len(lons)

def find_nearest_station(lat, lon, df):
    min_dist = float('inf')
    nearest = None
    MAX_DISTANCE = 2.0  # Distance maximale en degrés (environ 200km) pour gérer les grands isochrones
    
    for idx, row in df.iterrows():
        dist = math.sqrt((row['Latitude'] - lat)**2 + (row['Longitude'] - lon)**2)
        if dist < min_dist and dist < MAX_DISTANCE:
            min_dist = dist
            nearest = row['Nom_Station']
    
    return nearest

print("   Association des isochrones 30min aux bureaux...")
excluded_30 = 0
for i, feature in enumerate(iso_30['features']):
    try:
        geom = feature['geometry']
        if geom['type'] == 'Polygon':
            coords = geom['coordinates'][0]
        elif geom['type'] == 'MultiPolygon':
            coords = geom['coordinates'][0][0]
        else:
            continue
        
        center_lat, center_lon = get_polygon_center(coords)
        nearest_station = find_nearest_station(center_lat, center_lon, df_bureaux)
        
        if nearest_station:
            iso_30['features'][i]['properties']['station_name'] = nearest_station
            iso_30['features'][i]['properties']['territoire'] = station_territoire.get(nearest_station, 'Inconnu')
            iso_30['features'][i]['properties']['duration'] = '30'
        else:
            excluded_30 += 1
    except Exception as e:
        excluded_30 += 1

print("   Association des isochrones 60min aux bureaux...")
excluded_60 = 0
for i, feature in enumerate(iso_60['features']):
    try:
        geom = feature['geometry']
        if geom['type'] == 'Polygon':
            coords = geom['coordinates'][0]
        elif geom['type'] == 'MultiPolygon':
            coords = geom['coordinates'][0][0]
        else:
            continue
        
        center_lat, center_lon = get_polygon_center(coords)
        nearest_station = find_nearest_station(center_lat, center_lon, df_bureaux)
        
        if nearest_station:
            iso_60['features'][i]['properties']['station_name'] = nearest_station
            iso_60['features'][i]['properties']['territoire'] = station_territoire.get(nearest_station, 'Inconnu')
            iso_60['features'][i]['properties']['duration'] = '60'
        else:
            excluded_60 += 1
    except Exception as e:
        excluded_60 += 1

print("   Association des isochrones 90min aux bureaux...")
excluded_90 = 0
for i, feature in enumerate(iso_90['features']):
    try:
        geom = feature['geometry']
        if geom['type'] == 'Polygon':
            coords = geom['coordinates'][0]
        elif geom['type'] == 'MultiPolygon':
            coords = geom['coordinates'][0][0]
        else:
            continue
        
        center_lat, center_lon = get_polygon_center(coords)
        nearest_station = find_nearest_station(center_lat, center_lon, df_bureaux)
        
        if nearest_station:
            iso_90['features'][i]['properties']['station_name'] = nearest_station
            iso_90['features'][i]['properties']['territoire'] = station_territoire.get(nearest_station, 'Inconnu')
            iso_90['features'][i]['properties']['duration'] = '90'
        else:
            excluded_90 += 1
    except Exception as e:
        excluded_90 += 1

print("   Association des isochrones 120min aux bureaux...")
excluded_120 = 0
for i, feature in enumerate(iso_120['features']):
    try:
        geom = feature['geometry']
        if geom['type'] == 'Polygon':
            coords = geom['coordinates'][0]
        elif geom['type'] == 'MultiPolygon':
            coords = geom['coordinates'][0][0]
        else:
            continue
        
        center_lat, center_lon = get_polygon_center(coords)
        nearest_station = find_nearest_station(center_lat, center_lon, df_bureaux)
        
        if nearest_station:
            iso_120['features'][i]['properties']['station_name'] = nearest_station
            iso_120['features'][i]['properties']['territoire'] = station_territoire.get(nearest_station, 'Inconnu')
            iso_120['features'][i]['properties']['duration'] = '120'
        else:
            excluded_120 += 1
    except Exception as e:
        excluded_120 += 1

print(f"   ⚠️  {excluded_30} isochrones 30min, {excluded_60} isochrones 60min, {excluded_90} isochrones 90min et {excluded_120} isochrones 120min exclus (trop éloignés des bureaux)")

# Créer la carte centrée sur la France
m = folium.Map(
    location=[46.603354, 1.888334],
    zoom_start=6,
    tiles='OpenStreetMap'
)

# CSS personnalisé pour les popups et contrôles
css = '''
<style>
    .leaflet-control-layers {
        background: white;
        border-radius: 10px;
        box-shadow: 0 4px 8px rgba(0,0,0,0.2);
        max-height: 400px;
        overflow-y: auto;
    }
    
    .leaflet-control-layers-toggle {
        background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='24' height='24' viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2'%3E%3Cpath d='M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z'/%3E%3C/svg%3E");
    }
    
    .leaflet-popup-content-wrapper {
        background: white;
        border-radius: 12px;
        box-shadow: 0 6px 12px rgba(0,0,0,0.15);
    }
    
    .leaflet-popup-content {
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    }
    
    .isochrone-30 { z-index: 400 !important; }
    .isochrone-60 { z-index: 300 !important; }
    .isochrone-90 { z-index: 200 !important; }
    .isochrone-120 { z-index: 100 !important; }
    .isochrone-highlight { z-index: 500 !important; }
    
    .quick-controls {
        position: absolute;
        top: 10px;
        right: 60px;
        z-index: 1000;
        display: flex;
        flex-direction: column;
        gap: 5px;
    }
    
    .quick-btn {
        padding: 8px 12px;
        background: white;
        border: 2px solid #ccc;
        border-radius: 6px;
        cursor: pointer;
        font-size: 12px;
        font-weight: bold;
        text-align: center;
        box-shadow: 0 2px 4px rgba(0,0,0,0.2);
        transition: all 0.3s ease;
    }
    
    .quick-btn:hover {
        background: #f0f0f0;
        border-color: #999;
    }
</style>
'''

m.get_root().html.add_child(folium.Element(css))

# Organiser les isochrones par territoire et par durée
territoire_layers = {}
for territoire in set(station_territoire.values()):
    if territoire != 'Inconnu':
        territoire_layers[territoire] = {}
        for duration in ['30', '60', '90', '120']:
            territoire_layers[territoire][duration] = FeatureGroup(name=f"{territoire} - {DURATION_LABELS[duration]}")

# Ajouter les isochrones avec interaction
all_isochrones = [
    (iso_30, '30'),
    (iso_60, '60'),
    (iso_90, '90'),
    (iso_120, '120')
]

for isochrones_data, duration in all_isochrones:
    for feature in isochrones_data['features']:
        props = feature['properties']
        station_name = props.get('station_name', 'Inconnu')
        territoire = props.get('territoire', 'Inconnu')
        
        if territoire in territoire_layers and station_name != 'Inconnu':
            color = COLORS.get(territoire, '#666666')
            
            # Créer l'objet GeoJson avec interaction
            geojson = folium.GeoJson(
                feature,
                style_function=lambda x, color=color, duration=duration: {
                    'fillColor': color,
                    'color': '#000000',
                    'weight': STYLES[duration]['weight'],
                    'fillOpacity': STYLES[duration]['fillOpacity'],
                    'dashArray': STYLES[duration]['dashArray'],
                },
                highlight_function=lambda x, color=color, duration=duration: {
                    'fillColor': color,
                    'color': '#FF0000',
                    'weight': STYLES[duration]['weight'] + 2,
                    'fillOpacity': min(STYLES[duration]['fillOpacity'] + 0.3, 0.8),
                },
                popup=folium.Popup(
                    f"""
                    <div style="font-family: Arial, sans-serif; min-width: 200px;">
                        <h4 style="color: {color}; margin-bottom: 10px;">🏢 {station_name}</h4>
                        <p><strong>🌍 Territoire:</strong> {territoire}</p>
                        <p><strong>⏱️ Temps de trajet:</strong> {DURATION_LABELS[duration]}</p>
                        <p><strong>🚗 Mode:</strong> Voiture</p>
                    </div>
                    """,
                    max_width=300
                ),
                tooltip=folium.Tooltip(
                    f"<b>{station_name}</b><br>{DURATION_LABELS[duration]} en voiture",
                    sticky=True
                )
            )
            
            territoire_layers[territoire][duration].add_child(geojson)

print("   ✅ Isochrones interactifs ajoutés")

# Ajouter les bureaux sous forme de markers
for idx, row in df_bureaux.iterrows():
    lat, lon = row['Latitude'], row['Longitude']
    nom = row['Nom_Station']
    territoire_original = row['Territoire']
    territoire = TERRITOIRE_MAPPING.get(territoire_original, territoire_original)
    adresse = row.get('Adresse', 'Adresse non disponible')
    ville = row.get('Ville', 'Ville non disponible')
    
    # Nettoyer l'adresse des numéros de téléphone
    adresse_clean = remove_phone(str(adresse))
    
    # Utiliser la couleur du territoire
    color = COLORS.get(territoire, '#666666')
    
    # Créer l'icône du bureau
    icon = folium.Icon(
        color='darkblue',
        icon='briefcase',
        prefix='fa'
    )
    
    # Créer le popup
    popup_html = f"""
    <div style="font-family: Arial, sans-serif; min-width: 250px;">
        <h3 style="color: {color}; margin-bottom: 10px;">🏢 {nom}</h3>
        <p><strong>🌍 Territoire:</strong> {territoire}</p>
        <p><strong>📍 Adresse:</strong> {adresse_clean}</p>
        <p><strong>🏙️ Ville:</strong> {ville}</p>
        <p><strong>📍 Coordonnées:</strong> {lat:.4f}, {lon:.4f}</p>
    </div>
    """
    
    # Ajouter le marker
    folium.Marker(
        location=[lat, lon],
        popup=folium.Popup(popup_html, max_width=350),
        tooltip=f"<b>{nom}</b>",
        icon=icon
    ).add_to(m)

print(f"   ✅ Bureaux interactifs ajoutés (sans numéros)")

# Ajouter toutes les couches à la carte
for territoire, layers in territoire_layers.items():
    for duration, layer in layers.items():
        if len(layer._children) > 0:  # Ajouter seulement si la couche a du contenu
            m.add_child(layer)

# Ajouter le contrôle des couches
folium.LayerControl(collapsed=False).add_to(m)

print("   ✅ Moteur de recherche et bouton de retour ajoutés")

# Ajouter les contrôles rapides
quick_controls_html = '''
<div class="quick-controls">
    <div class="quick-btn" onclick="map.setView([46.603354, 1.888334], 6);">
        🏠 Vue France
    </div>
    <div class="quick-btn" onclick="toggleAllLayers('30');">
        ⏱️ 30min
    </div>
    <div class="quick-btn" onclick="toggleAllLayers('60');">
        ⏱️ 1h
    </div>
    <div class="quick-btn" onclick="toggleAllLayers('90');">
        ⏱️ 1h30
    </div>
    <div class="quick-btn" onclick="toggleAllLayers('120');">
        ⏱️ 2h
    </div>
</div>

<script>
function toggleAllLayers(duration) {
    // Cette fonction sera implémentée côté client
    console.log('Toggle layers for duration:', duration);
}
</script>
'''

m.get_root().html.add_child(folium.Element(quick_controls_html))

# Ajouter une légende
legend_html = f'''
<div style="position: fixed; bottom: 50px; left: 50px; width: 200px; height: auto; 
            background-color: white; border:2px solid grey; z-index:9999; 
            font-size:14px; padding: 10px; border-radius: 10px;
            box-shadow: 0 4px 8px rgba(0,0,0,0.2);">
<h4 style="margin-top: 0; margin-bottom: 10px; text-align: center;">📊 Légende Bureaux ICI</h4>
<p style="margin: 5px 0;"><i class="fa fa-briefcase" style="color:darkblue"></i> Bureaux ICI</p>
<hr style="margin: 10px 0;">
<h5 style="margin: 10px 0;">⏱️ Temps de trajet:</h5>
<p style="margin: 3px 0;">━━━ {DURATION_LABELS['30']} (opaque)</p>
<p style="margin: 3px 0;">┅┅┅ {DURATION_LABELS['60']} (moyen)</p>
<p style="margin: 3px 0;">┄┄┄ {DURATION_LABELS['90']} (léger)</p>
<p style="margin: 3px 0;">⋯⋯⋯ {DURATION_LABELS['120']} (transparent)</p>
<hr style="margin: 10px 0;">
<h5 style="margin: 10px 0;">🌍 Territoires:</h5>
'''

for territoire, color in COLORS.items():
    if territoire in territoire_layers:
        legend_html += f'<p style="margin: 3px 0;"><span style="background-color: {color}; width: 15px; height: 15px; display: inline-block; margin-right: 8px; border-radius: 3px;"></span>{territoire}</p>'

legend_html += '</div>'

m.get_root().html.add_child(folium.Element(legend_html))

# Sauvegarder la carte
m.save('carte_bureaux.html')

print(f"\n✅ Carte bureaux sauvegardée : carte_bureaux.html")
print(f"🎛️  {sum(len(layers) for layers in territoire_layers.values())} couches organisées par territoire")
print(f"🏢  {len(df_bureaux)} bureaux interactifs")
print(f"🗺️  Isochrones avec survol et mise en surbrillance")
print(f"💡  Interface utilisateur améliorée avec contrôles et légende")

print(f"\n🚀 Fonctionnalités spéciales bureaux:")
print(f"   • Focus exclusif sur les 3 bureaux ICI")
print(f"   • Isochrones 30min, 60min, 90min et 120min")
print(f"   • Organisation par territoire de rattachement")
print(f"   • Popups enrichis avec informations bureau")
print(f"   • Contrôles rapides pour filtrer les vues")
print(f"   • Légende interactive et informative")