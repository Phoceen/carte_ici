# =============================================================================
# CARTE DES STATIONS ICI - Script simplifié pour débutant
# =============================================================================
# Ce script crée une carte interactive de France avec :
# - Les zones de couverture (isochrones) de chaque station
# - Les marqueurs des stations ICI
# =============================================================================

# -----------------------------------------------------------------------------
# ÉTAPE 1 : Importer les bibliothèques nécessaires
# -----------------------------------------------------------------------------
import pandas as pd      # Pour lire et manipuler les données CSV
import folium            # Pour créer des cartes interactives
from folium import FeatureGroup  # Pour grouper des éléments sur la carte
from folium.plugins import Geocoder  # Pour la barre de recherche
import json              # Pour lire les fichiers GeoJSON

print("📦 Bibliothèques chargées avec succès !")

# -----------------------------------------------------------------------------
# ÉTAPE 2 : Définir les couleurs pour chaque territoire
# -----------------------------------------------------------------------------
# Chaque territoire a sa propre couleur pour être facilement identifiable
COULEURS_TERRITOIRES = {
    'Nord-Est': '#e41a1c',      # Rouge
    'Nord-Ouest': '#377eb8',    # Bleu
    'Centre': '#4daf4a',        # Vert
    'Centre-Est': '#984ea3',    # Violet
    'Centre-Sud-Ouest': '#ff7f00',  # Orange
    'Sud-Med': '#f0e130',       # Jaune
    'Paris': '#a65628',         # Marron
}

# Noms des durées pour l'affichage
DUREES = {
    '30': '30 minutes',
    '60': '1 heure',
    '90': '1h30',
    '120': '2 heures'
}

# Styles visuels pour chaque durée (plus c'est court, plus c'est visible)
STYLES = {
    '30':  {'opacite': 0.5, 'epaisseur': 2, 'tirets': None},
    '60':  {'opacite': 0.35, 'epaisseur': 1.5, 'tirets': '8, 4'},
    '90':  {'opacite': 0.2, 'epaisseur': 1.5, 'tirets': '10, 5'},
    '120': {'opacite': 0.1, 'epaisseur': 1, 'tirets': '15, 5'},
}

print("🎨 Couleurs et styles définis !")

# -----------------------------------------------------------------------------
# ÉTAPE 3 : Charger les données des stations
# -----------------------------------------------------------------------------
# Lire le fichier CSV contenant les informations des stations
df = pd.read_csv('stations_updated_coordinates.csv', sep=';')

# Filtrer pour garder uniquement les stations ICI (pas les RER ni Bureaux)
df_ici = df[df['Type'] == 'ICI'].copy()

print(f"📍 {len(df_ici)} stations ICI chargées !")

# -----------------------------------------------------------------------------
# ÉTAPE 4 : Charger les fichiers GeoJSON des isochrones
# -----------------------------------------------------------------------------
# Les isochrones sont les zones de couverture (30min, 1h, 1h30, 2h)
def charger_isochrones(duree):
    """Charge un fichier GeoJSON d'isochrones ICI pour une durée donnée"""
    # Priorité aux fichiers séparés ICI only
    fichiers_possibles = [
        f'isochrones_{duree}min_stations_ici_only.geojson',  # Fichiers séparés (préférés)
        f'isochrones_{duree}min_stations.geojson'            # Fichiers mixtes (fallback)
    ]
    
    for fichier in fichiers_possibles:
        try:
            with open(fichier, 'r') as f:
                donnees = json.load(f)
            print(f"   ✅ Isochrones {duree}min chargés ({len(donnees['features'])} zones) depuis {fichier}")
            return donnees
        except FileNotFoundError:
            continue
    
    print(f"   ⚠️ Aucun fichier d'isochrones {duree}min trouvé")
    return {'type': 'FeatureCollection', 'features': []}

print("\n📂 Chargement des isochrones...")
isochrones_30 = charger_isochrones('30')
isochrones_60 = charger_isochrones('60')
isochrones_90 = charger_isochrones('90')
isochrones_120 = charger_isochrones('120')

# -----------------------------------------------------------------------------
# ÉTAPE 5 : Créer la carte de base
# -----------------------------------------------------------------------------
# Créer une carte centrée sur la France
carte = folium.Map(
    location=[46.6, 2.5],    # Centre de la France (latitude, longitude)
    zoom_start=6,            # Niveau de zoom initial
    tiles='cartodbpositron'  # Style de fond de carte (clair et épuré)
)

print("\n🗺️ Carte de base créée !")

# -----------------------------------------------------------------------------
# ÉTAPE 6 : Créer les groupes de calques (pour le contrôle des couches)
# -----------------------------------------------------------------------------
# Chaque groupe peut être activé/désactivé dans le panneau de contrôle
groupe_120min = FeatureGroup(name='🟡 Zones 2h', show=False)
groupe_90min = FeatureGroup(name='🟠 Zones 1h30', show=False)
groupe_60min = FeatureGroup(name='🔵 Zones 1h', show=True)
groupe_30min = FeatureGroup(name='🟢 Zones 30min', show=True)
groupe_stations = FeatureGroup(name='📍 Stations ICI', show=True)

# -----------------------------------------------------------------------------
# ÉTAPE 7 : Fonction pour ajouter les isochrones à la carte
# -----------------------------------------------------------------------------
def ajouter_isochrones(donnees_geojson, groupe, duree):
    """
    Ajoute les zones isochrones à un groupe de la carte
    
    Paramètres:
    - donnees_geojson : les données GeoJSON chargées
    - groupe : le groupe de calques où ajouter les zones
    - duree : '30', '60', '90' ou '120'
    """
    style = STYLES[duree]
    
    for feature in donnees_geojson['features']:
        # Récupérer les informations de la station
        props = feature['properties']
        
        # Gérer les différentes structures de données :
        # - 30min et 60min : propriété 'station_name'
        # - 90min et 120min : propriété 'station'
        if 'station_name' in props:
            nom_station = props.get('station_name', 'Inconnue')
            territoire = props.get('territoire', 'Inconnu')
        else:
            nom_station = props.get('station', 'Inconnue')
            # Pour les fichiers 90min et 120min, on doit récupérer le territoire
            # depuis le CSV des stations en matchant le nom (en retirant le préfixe "ici ")
            territoire = 'Inconnu'
            nom_station_clean = nom_station.replace('ici ', '').strip()
            for _, station in df_ici.iterrows():
                station_clean = station['Nom_Station'].replace('ici ', '').strip()
                if station_clean.lower() == nom_station_clean.lower():
                    territoire = station['Territoire']
                    break
        
        # Récupérer la couleur du territoire
        couleur = COULEURS_TERRITOIRES.get(territoire, '#888888')
        
        # Créer le texte qui apparaît au survol
        texte_survol = f"{nom_station} - {DUREES[duree]}"
        
        # Créer la zone colorée sur la carte
        geojson = folium.GeoJson(
            feature,
            # Style normal de la zone
            style_function=lambda x, c=couleur, s=style: {
                'fillColor': c,           # Couleur de remplissage
                'color': '#333333',        # Couleur de la bordure
                'weight': s['epaisseur'],  # Épaisseur de la bordure
                'fillOpacity': s['opacite'],  # Opacité du remplissage
                'dashArray': s['tirets']   # Style de ligne (tirets ou continu)
            },
            # Style quand on survole la zone
            highlight_function=lambda x, c=couleur: {
                'fillColor': c,
                'color': '#FF0000',        # Bordure rouge au survol
                'weight': 4,               # Bordure plus épaisse
                'fillOpacity': 0.7         # Plus opaque
            },
            # Infobulle au survol
            tooltip=texte_survol
        )
        
        # Ajouter la zone au groupe
        geojson.add_to(groupe)

# -----------------------------------------------------------------------------
# ÉTAPE 8 : Ajouter tous les isochrones à la carte
# -----------------------------------------------------------------------------
print("\n🎯 Ajout des zones de couverture...")

# Important : ajouter dans l'ordre inverse (2h en premier, 30min en dernier)
# pour que les zones les plus petites soient au premier plan
ajouter_isochrones(isochrones_120, groupe_120min, '120')
ajouter_isochrones(isochrones_90, groupe_90min, '90')
ajouter_isochrones(isochrones_60, groupe_60min, '60')
ajouter_isochrones(isochrones_30, groupe_30min, '30')

print("   ✅ Zones de couverture ajoutées !")

# -----------------------------------------------------------------------------
# ÉTAPE 9 : Ajouter les marqueurs des stations
# -----------------------------------------------------------------------------
print("\n📍 Ajout des stations...")

for index, station in df_ici.iterrows():
    # Récupérer les informations de la station
    nom = station['Nom_Station']
    latitude = station['Latitude']
    longitude = station['Longitude']
    territoire = station['Territoire']
    
    # Récupérer la couleur du territoire
    couleur = COULEURS_TERRITOIRES.get(territoire, '#888888')
    
    # Nettoyer le nom pour l'affichage
    nom_court = nom.replace('ici ', '')
    
    # Créer le contenu de la popup (fenêtre qui s'ouvre au clic)
    popup_html = f"""
    <div style="width:200px; text-align:center;">
        <h4 style="color:{couleur}; margin:5px 0;">{nom}</h4>
        <p><b>Territoire:</b> {territoire}</p>
        <p><b>Directeur:</b> {station['Directeur.rice']}</p>
    </div>
    """
    
    # Créer le texte au survol
    texte_survol = f"<b>{nom_court}</b><br>{territoire}"
    
    # Ajouter un cercle blanc en arrière-plan (pour la visibilité)
    folium.CircleMarker(
        location=[latitude, longitude],
        radius=12,
        color='white',
        fill=True,
        fillColor='white',
        fillOpacity=1,
        weight=0
    ).add_to(groupe_stations)
    
    # Ajouter le marqueur coloré de la station
    folium.CircleMarker(
        location=[latitude, longitude],
        radius=10,
        popup=folium.Popup(popup_html, max_width=250),
        tooltip=texte_survol,
        color='white',           # Bordure blanche
        fill=True,
        fillColor=couleur,       # Couleur du territoire
        fillOpacity=0.9,
        weight=3                 # Épaisseur de la bordure
    ).add_to(groupe_stations)

print(f"   ✅ {len(df_ici)} stations ajoutées !")

# -----------------------------------------------------------------------------
# ÉTAPE 10 : Ajouter les groupes à la carte
# -----------------------------------------------------------------------------
# L'ordre d'ajout détermine l'ordre d'affichage (dernier ajouté = premier plan)
groupe_120min.add_to(carte)
groupe_90min.add_to(carte)
groupe_60min.add_to(carte)
groupe_30min.add_to(carte)
groupe_stations.add_to(carte)

# -----------------------------------------------------------------------------
# ÉTAPE 11 : Ajouter le panneau de contrôle des calques
# -----------------------------------------------------------------------------
folium.LayerControl(collapsed=False).add_to(carte)

# -----------------------------------------------------------------------------
# ÉTAPE 11.5 : Ajouter la barre de recherche
# -----------------------------------------------------------------------------
geocodeur = Geocoder(
    collapsed=False,
    position='bottomright',
    placeholder='🔍 Rechercher une commune ou adresse...',
    error_message='Lieu introuvable'
)
geocodeur.add_to(carte)

# -----------------------------------------------------------------------------
# ÉTAPE 11.6 : Ajouter le bouton de retour à la vue France
# -----------------------------------------------------------------------------
bouton_france_html = '''
<div style="position: fixed; top: 130px; left: 10px; z-index: 1000;">
    <button onclick="resetToFranceView()" 
            style="background: linear-gradient(135deg, #ff6b6b, #ee5a24); 
                   color: white; border: none; padding: 10px 15px; 
                   border-radius: 20px; font-size: 12px; font-weight: bold;
                   box-shadow: 0 3px 10px rgba(0,0,0,0.2); 
                   cursor: pointer; display: flex; align-items: center; gap: 5px;
                   transition: all 0.3s ease;">
        🇫🇷 <span>Vue France</span>
    </button>
</div>

<script>
// Variables globales pour la gestion de la vue
var mapInstance = null;
var searchMarker = null;

// Fonction pour initialiser la référence à la carte
function initMap() {
    for (var key in window) {
        if (key.startsWith('map_') && window[key]) {
            mapInstance = window[key];
            console.log('✅ Carte initialisée:', key);
            return true;
        }
    }
    return false;
}

// Fonction pour remettre la vue sur la France et supprimer le marqueur de recherche
function resetToFranceView() {
    if (!mapInstance) {
        if (!initMap()) {
            console.error('❌ Impossible de trouver la carte');
            return;
        }
    }
    
    // Remettre le zoom et la position sur la France
    mapInstance.setView([46.6, 2.5], 6);
    
    // Supprimer tous les marqueurs de recherche
    mapInstance.eachLayer(function(layer) {
        // Supprimer les marqueurs de géocodage
        if (layer.options && (layer.options.className === 'leaflet-control-geocoder-icon' || 
            layer._icon || (layer.options.icon && layer.options.icon.className))) {
            // Si c'est un marqueur (pas nos stations)
            if (!layer.options.fillColor) { // Nos stations ont fillColor, les marqueurs de recherche non
                try {
                    mapInstance.removeLayer(layer);
                } catch(e) {
                    // Ignore les erreurs de suppression
                }
            }
        }
    });
    
    // Alternative : supprimer via le geocoder si possible
    try {
        var geocoder = document.querySelector('.leaflet-control-geocoder');
        if (geocoder && geocoder._geocoder) {
            geocoder._geocoder._markers.forEach(function(marker) {
                mapInstance.removeLayer(marker);
            });
            geocoder._geocoder._markers = [];
        }
    } catch(e) {
        console.log('Méthode alternative de nettoyage non disponible');
    }
    
    console.log('🇫🇷 Vue France restaurée');
}

// Initialiser au chargement
setTimeout(function() {
    initMap();
}, 2000);
</script>
'''
carte.get_root().html.add_child(folium.Element(bouton_france_html))

# -----------------------------------------------------------------------------
# ÉTAPE 12 : Ajouter une légende
# -----------------------------------------------------------------------------
legende_html = '''
<div style="position: fixed; bottom: 20px; left: 20px; z-index: 1000; 
            background-color: white; padding: 15px; border-radius: 10px;
            border: 2px solid #ccc; font-size: 12px; box-shadow: 0 4px 8px rgba(0,0,0,0.2);">
    <h4 style="margin: 0 0 10px 0;">🗺️ Légende</h4>
    
    <b>Territoires :</b><br>
    <span style="color: #e41a1c;">●</span> Nord-Est &nbsp;
    <span style="color: #377eb8;">●</span> Nord-Ouest<br>
    <span style="color: #4daf4a;">●</span> Centre &nbsp;
    <span style="color: #984ea3;">●</span> Centre-Est<br>
    <span style="color: #ff7f00;">●</span> Centre-Sud-Ouest &nbsp;
    <span style="color: #f0e130;">●</span> Sud-Med<br>
    <span style="color: #a65628;">●</span> Paris
    
    <hr style="margin: 10px 0;">
    
    <b>Temps de transport :</b><br>
    ━━━ 30 minutes (zone la plus foncée)<br>
    ╴╴╴ 1 heure<br>
    ┅┅┅ 1h30<br>
    ┈┈┈ 2 heures (zone la plus claire)
</div>
'''
carte.get_root().html.add_child(folium.Element(legende_html))

# -----------------------------------------------------------------------------
# ÉTAPE 13 : Ajouter un titre
# -----------------------------------------------------------------------------
titre_html = '''
<div style="position: fixed; top: 10px; left: 50%; transform: translateX(-50%); z-index: 1000; 
            background: linear-gradient(135deg, #667eea, #764ba2); 
            color: white; padding: 12px 20px; border-radius: 25px;
            box-shadow: 0 4px 15px rgba(0,0,0,0.2); font-size: 13px; text-align: center;
            max-width: 600px; min-width: 400px;">
    <div style="display: flex; align-items: center; justify-content: center; flex-wrap: wrap; gap: 15px;">
        <div style="display: flex; align-items: center; gap: 8px;">
            <span style="font-size: 16px;">🎯</span>
            <strong>Carte des Stations ICI</strong>
        </div>
        <div style="font-size: 11px; opacity: 0.9;">
            🔍 Recherche en bas à droite
        </div>
        <div style="font-size: 11px; opacity: 0.9;">
            🖱️ Survolez les zones • 📍 Cliquez sur les stations
        </div>
    </div>
</div>
'''
carte.get_root().html.add_child(folium.Element(titre_html))

# -----------------------------------------------------------------------------
# ÉTAPE 14 : Sauvegarder la carte
# -----------------------------------------------------------------------------
nom_fichier = 'carte_stations_ici.html'
carte.save(nom_fichier)

print(f"\n" + "="*50)
print(f"✅ CARTE CRÉÉE AVEC SUCCÈS !")
print(f"="*50)
print(f"📁 Fichier : {nom_fichier}")
print(f"📍 Stations : {len(df_ici)}")
print(f"🗺️ Zones : 30min, 1h, 1h30, 2h")
print(f"\n💡 Ouvrez le fichier {nom_fichier} dans votre navigateur !")
