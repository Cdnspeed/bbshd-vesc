import re,math
class Q(str):pass
def parse(s):
    st=[[]]
    for m in re.finditer(r'"((?:\\.|[^"\\])*)"|([()])|([^\s()"]+)',s):
        q,p,a=m.groups()
        if p=='(':st.append([])
        elif p==')':
            x=st.pop();st[-1].append(x)
        else:st[-1].append(Q(q) if q is not None else a)
    return st[0][0]
def g(x,k):return [y for y in x if isinstance(y,list) and y and y[0]==k]
def ser(x,d=0):
    o='('
    for i,y in enumerate(x):
        if i and not(isinstance(y,list) and d<3):o+=' '
        if isinstance(y,list):o+=('\n'+'\t'*(d+1) if d<3 else '')+ser(y,d+1)
        else:o+='"'+y+'"' if isinstance(y,Q) else y
    return o+')'
def ref(f):return [p[2] for p in g(f,'property') if p[1]=='Reference'][0]
