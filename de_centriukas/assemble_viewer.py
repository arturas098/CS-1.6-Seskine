import json,base64
from pathlib import Path
# Run from the extracted project directory. Rebuild the standalone HTML from the included assets.
p=Path(__file__).parent
s=(p/'viewer_template.html').read_text();inst=json.loads((p/'monoliths.json').read_text())['buildings'];keys=['label','x','y','angle','sx','sy','extra_floors','estimated_floors','ground_med','base_offset','tech_scale','template_upper_roof','top_roof_rel','edge'];simple=[{k:b[k] for k in keys} for b in inst]
s=s.replace('__DATA__',base64.b64encode((p/'terrain_2m.png').read_bytes()).decode()).replace('__MONO_DATA__',base64.b64encode((p/'monolith_mesh.gz').read_bytes()).decode()).replace('__MONO_INST__',json.dumps(simple,separators=(',',':')))
(p/'index.html').write_text(s)
