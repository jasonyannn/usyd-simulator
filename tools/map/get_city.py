"""Downloads City of Sydney open data (CC BY 4.0) for the map area. usage: get_city.py <folder>"""
import json,sys,urllib.request,urllib.parse
B='https://services1.arcgis.com/cNVyNtjGVZybOQWZ/arcgis/rest/services';BOX='151.1755,-33.8995,151.2035,-33.8805'
def g(u):return json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'map-script/1.0'}),timeout=60))
for n,o in(('Trees','Trees'),('Register_of_Significant_Trees_view','Register'),('Lights','Lights'),('Light_poles','Light_poles'),('Smart_poles','Smart_poles')):
    lid=g(f'{B}/{n}/FeatureServer?f=json')['layers'][0]['id'];F=[]
    while True:
        q=dict(where='1=1',outFields='*',outSR=4326,f='json',resultOffset=len(F),resultRecordCount=1000,geometry=BOX,geometryType='esriGeometryEnvelope',inSR=4326,spatialRel='esriSpatialRelIntersects')
        d=g(f'{B}/{n}/FeatureServer/{lid}/query?'+urllib.parse.urlencode(q));f=d.get('features',[]);F+=f
        if not f or not d.get('exceededTransferLimit'):break
    json.dump(F,open(f'{sys.argv[1]}/{o}.json','w'));print(o,len(F))
