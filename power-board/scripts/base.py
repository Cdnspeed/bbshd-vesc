import json,math,numpy as np
from shapely.geometry import *;from shapely.ops import unary_union
from shapely.affinity import translate,rotate
d=json.load(open('/mnt/project-files/Shrimp-18FET-R11/Logic board interface.json'))
B=Polygon(json.loads(d['power_board_outline']) if isinstance(d['power_board_outline'],str) else d['power_board_outline'])
SC=np.array(list(d['standoffs'].values()))
H=np.array([130.,100.])
L=16.0;WD=10.3   # over solder pads x over body
