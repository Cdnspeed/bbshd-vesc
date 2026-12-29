import json,sys;sys.path.insert(0,'/root/w');from frame import f2k
f=sys.argv[1];R=json.load(open(f));P=[(153.9,75.1),(162.2,75.1),(162.2,86.0),(153.9,86.0)]
R['zones']=[['GND',['In4.Cu'],[f2k(*p) for p in P],2]];json.dump(R,open(f,'w'))
