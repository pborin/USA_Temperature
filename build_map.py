"""Render a coordinate selector from Natural Earth geometry and approximate capital positions."""
from pathlib import Path
import geopandas as gpd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from pyproj import Transformer
import json

assets = Path(__file__).resolve().parent / 'assets'
states = gpd.read_file(assets / 'states.geojson').set_index("postal")
# Latitude, longitude (west positive) rounded for display. Not surveyed positions.
capitals = dict(AL=(32.38,86.30),AZ=(33.45,112.07),AR=(34.75,92.29),CA=(38.58,121.49),
 CO=(39.74,104.99),CT=(41.76,72.68),DE=(39.16,75.52),FL=(30.44,84.28),
 GA=(33.75,84.39),ID=(43.62,116.20),IL=(39.80,89.65),IN=(39.77,86.16),
 IA=(41.59,93.62),KS=(39.05,95.68),KY=(38.20,84.87),LA=(30.45,91.19),
 ME=(44.31,69.78),MD=(38.98,76.49),MA=(42.36,71.06),MI=(42.73,84.56),
 MN=(44.95,93.09),MS=(32.30,90.18),MO=(38.58,92.17),MT=(46.59,112.04),
 NE=(40.81,96.68),NV=(39.16,119.77),NH=(43.21,71.54),NJ=(40.22,74.76),
 NM=(35.69,105.94),NY=(42.65,73.76),NC=(35.78,78.64),ND=(46.81,100.78),
 OH=(39.96,83.00),OK=(35.47,97.52),OR=(44.94,123.03),PA=(40.27,76.89),
 RI=(41.82,71.41),SC=(34.00,81.03),SD=(44.37,100.35),TN=(36.16,86.78),
 TX=(30.27,97.74),UT=(40.76,111.89),VT=(44.26,72.58),VA=(37.54,77.44),
 WA=(47.04,122.90),WV=(38.35,81.63),WI=(43.07,89.38),WY=(41.14,104.82),AK=(58.30,134.42))
fig = plt.figure(figsize=(11,6.4),dpi=100,facecolor='#f0f7fa')
points = {}
ink='#11384c'
def region(frame,epsg,box):
    ax=fig.add_axes(box)
    frame.to_crs(epsg).plot(ax=ax,edgecolor='white',linewidth=1.3,color='#85c4bf')
    ax.margins(.012)
    ax.axis('off')
    fig.canvas.draw()
    project=Transformer.from_crs(4326,epsg,always_xy=True)
    for ab,row in frame.iterrows():
        lat,lon=capitals[ab]
        x,y=ax.transData.transform(project.transform(-lon,lat))
        points[ab]=(round(x),round(640-y))
region(states.drop(['AK','HI']),5070,[0,.015,.877,.97])
region(states.loc[['AK']],3338,[.005,.006,.206,.24])
ax=fig.add_axes([0,0,1,1],frameon=False)
ax.set(xlim=(0,1100),ylim=(640,0))
ax.axis('off')
coords={}
east='VT NH MA RI CT NJ DE MD'.split()
for ab,(x,y) in points.items():
    if ab in east:
        y2=80+east.index(ab)*44
        ax.plot([x,967,1000],[y,y2,y2],color='#527587',lw=.85)
        ax.scatter(x,y,s=11,color=ink)
        x,y=1008,y2
    coords[states.loc[ab,'name']]=[x,y]
    ax.scatter(x,y,s=183,marker='*',color=ink,edgecolors='white',lw=.75,zorder=4)
    dx,dy={'WA':(19,-2),'MN':(-21,0),'IL':(0,-17),'PA':(-18,-6),'KY':(7,14),'VA':(-18,7),'FL':(21,5),'LA':(-17,-5),'TX':(1,-18),'MO':(-1,-17),'AK':(-22,0),'OH':(-16,-10),'WV':(16,5),'WY':(-20,-7),'ME':(13,-13),'KS':(-21,2),'NE':(-23,1)}.get(ab,(21,0) if ab in east else (0,17))
    ax.text(x+dx,y+dy,ab,color=ink,fontsize=10,ha='center',va='center',weight='bold')
fig.savefig(assets/'capital-stars.png',dpi=100)
(assets/'stars.json').write_text(json.dumps(coords,indent=2))
