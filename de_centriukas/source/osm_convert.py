import xml.etree.ElementTree as ET,json
from osgeo import osr
r=ET.parse('source/osm.xml').getroot()
a=osr.SpatialReference();a.ImportFromEPSG(4326);a.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
b=osr.SpatialReference();b.ImportFromEPSG(3346);b.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
tr=osr.CoordinateTransformation(a,b)
nodes={e.get('id'):tr.TransformPoint(float(e.get('lon')),float(e.get('lat')))[:2] for e in r.findall('node')}
def tags(e):return {t.get('k'):t.get('v') for t in e.findall('tag')}
out={'nodes':[{'id':e.get('id'),'xy':nodes[e.get('id')],'tags':tags(e)} for e in r.findall('node') if tags(e)],'ways':[],'relations':[]}
for e in r.findall('way'):
 ids=[n.get('ref') for n in e.findall('nd')];out['ways'].append({'id':e.get('id'),'tags':tags(e),'nodes':ids,'xy':[nodes[n] for n in ids if n in nodes]})
for e in r.findall('relation'):
 out['relations'].append({'id':e.get('id'),'tags':tags(e),'members':[m.attrib for m in e.findall('member')]})
json.dump(out,open('source/osm_lks.json','w'),ensure_ascii=False)
