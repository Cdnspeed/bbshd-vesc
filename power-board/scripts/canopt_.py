from place import *
import pickle
cans=pickle.load(open('cans.pkl','rb'))
ch=Polygon([(-6.5,-6.5),(6.5,-6.5),(6.5,4.0),(4.0,6.5),(-4.0,6.5),(-6.5,4.0)])
def cp(x,y,k):return translate(rotate(ch,k,origin=(0,0)),x,y)
