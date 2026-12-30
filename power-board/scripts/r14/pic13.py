import sys;sys.path.insert(0,'/tmp/w13/s14');from cu import *
s=open('/tmp/w13/fill.py').read();s=s[s.index("    import matplotlib;"):]
FL,TR,VI,Z=pickle.load(open('/tmp/w13/s14/fill.pkl','rb'))
import textwrap;s=textwrap.dedent(s).replace('/tmp/w13/fill.png','/mnt/project-files/Shrimp-12FET-R14/R14 copper by layer.png')
exec(s)
