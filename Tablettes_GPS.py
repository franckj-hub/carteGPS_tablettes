#!/usr/bin/env python
# coding: utf-8

# In[4]:


import pandas as pd
import folium
from folium import plugins
from collections import Counter
import math


# In[5]:


Mydata=pd.read_excel("Carto_Tablettes.xlsx")


# In[6]:


Mydata


# In[7]:


# Créer le DataFrame
df = pd.DataFrame(Mydata)


# In[8]:


# Nettoyer les données GPS (supprimer les 0,0)
df_clean = df[(df['Longitude'] != 0) & (df['Latitude'] != 0)].copy()


# In[9]:


print(f" Données après nettoyage GPS: {df_clean.shape}")


# In[10]:


# Convertir les virgules en points pour les coordonnées
df_clean['Longitude'] = df_clean['Longitude'].astype(str).str.replace(',', '.').astype(float)
df_clean['Latitude'] = df_clean['Latitude'].astype(str).str.replace(',', '.').astype(float)


# In[11]:


# Compter les devices par localisation
location_counts = df_clean.groupby(['Longitude', 'Latitude'])['Device ID'].nunique().reset_index()
location_counts.columns = ['Longitude', 'Latitude', 'Device_Count']

print(f"Nombre de localisations uniques: {len(location_counts)}")


# In[12]:


import folium
from folium.plugins import MarkerCluster

# Créer une nouvelle carte
m2 = folium.Map(
    location=[-3.5, 29.9],
    zoom_start=9,
    tiles='OpenStreetMap'
)

# Fonction pour choisir la couleur selon le nombre de devices
def get_color(count):
    if count <= 10:
        return 'green'
    elif count <= 20:
        return 'orange'
    else:
        return 'red'

# Fonction pour choisir la taille du cercle
def get_circle_size(count):
    return 15 + (count * 1.5)

# Créer un cluster de marqueurs
marker_cluster = MarkerCluster().add_to(m2)

# Ajouter chaque device avec un cercle de couleur
for idx, row in location_counts.iterrows():
    color = get_color(row['Device_Count'])
    
    html = f"""
    <div style="font-size: 12px; 
                font-weight: bold;
                color: white;
                background-color: {color};
                border-radius: 50%; 
                width: {get_circle_size(row['Device_Count'])}px;
                height: {get_circle_size(row['Device_Count'])}px;
                display: flex;
                align-items: center;
                justify-content: center;
                border: 2px solid white;
                box-shadow: 0 2px 4px rgba(0,0,0,0.3);">
        {row['Device_Count']}
    </div>
    """
    
    folium.Marker(
        location=[row['Latitude'], row['Longitude']],
        popup=f"{row['Device_Count']} tablettes",
        icon=folium.DivIcon(
            html=html,
            icon_size=(get_circle_size(row['Device_Count']), get_circle_size(row['Device_Count'])),
            icon_anchor=(get_circle_size(row['Device_Count']) / 2, get_circle_size(row['Device_Count']) / 2)
        )
    ).add_to(marker_cluster)

# Légende CORRIGÉE - position en bas à droite
legend_html = '''
<div style="position: fixed; 
            bottom: 30px; 
            right: 30px; 
            width: 260px; 
            height: auto; 
            background-color: white; 
            border: 2px solid #555; 
            z-index: 9999; 
            font-size: 14px; 
            padding: 15px; 
            border-radius: 10px;
            box-shadow: 0 4px 15px rgba(0,0,0,0.2);">
    
    <p style="margin: 0 0 15px 0; 
              font-weight: bold; 
              text-align: center;
              font-size: 15px;
              color: #333;
              border-bottom: 2px solid #e0e0e0;
              padding-bottom: 8px;">
        LÉGENDE DES TABLETTES
    </p>
    
    <div style="display: flex; justify-content: space-between; align-items: center; margin: 10px 0;">
        <span style="font-size: 13px; color: #333;">1-10 tablettes</span>
        <div style="width: 20px; height: 20px; background-color: green; border-radius: 50%; border: 2px solid white; box-shadow: 0 2px 4px rgba(0,0,0,0.3);"></div>
    </div>
    
    <div style="display: flex; justify-content: space-between; align-items: center; margin: 10px 0;">
        <span style="font-size: 13px; color: #333;">11-20 tablettes</span>
        <div style="width: 20px; height: 20px; background-color: orange; border-radius: 50%; border: 2px solid white; box-shadow: 0 2px 4px rgba(0,0,0,0.3);"></div>
    </div>
    
    <div style="display: flex; justify-content: space-between; align-items: center; margin: 10px 0;">
        <span style="font-size: 13px; color: #333;">21+ tablettes</span>
        <div style="width: 20px; height: 20px; background-color: red; border-radius: 50%; border: 2px solid white; box-shadow: 0 2px 4px rgba(0,0,0,0.3);"></div>
    </div>
</div>
'''
m2.get_root().html.add_child(folium.Element(legend_html))

# Titre
title_html = '''
<h3 align="center" style="font-size: 18px; margin: 10px; color: #333;">
    <b>Distribution Géographique des Tablettes</b>
</h3>
'''
m2.get_root().html.add_child(folium.Element(title_html))

print("Carte générée avec légende corrigée en bas à droite!")

m2


# In[28]:


# Sauvegarde de la carte en fichier HTML
m2.save("distribution_tablettes.html")

