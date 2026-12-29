import sys;sys.path.insert(0,'/tmp/w13');from sol import *
def sel(refs,num,net):return [x for x in PADS if x[0] in refs and x[1]==num and x[2]==net]
t=[.07]*6
ORD=[('Q1','Q2'),('Q3','Q4'),('Q7','Q8'),('Q5','Q6'),('Q11','Q12'),('Q9','Q10')]
def job(k):
    if k=='V':r=solve('V_IN',[(sel([h],'D','V_IN'),100/6) for h,_ in ORD],sel(['H11'],'1','V_IN'),t)
    elif k=='G':r=solve('GND',[(sel([s],'1','GND'),100/3) for s in('R119','R121','R123')],sel(['H12'],'1','GND'),t)
    else:
        n,j=k;p='ABC'[j];q=ORD[2*j:2*j+2]
        if n=='L':r=solve('LS_'+p,[(sel([l],'S','LS_'+p),100/2) for _,l in q],sel([('R119','R121','R123')[j]],'2','LS_'+p),t)
        if n=='H':r=solve('SH_'+p,[(sel([h],'S','SH_'+p),100/2) for h,_ in q],sel([('H8','H9','H10')[j]],'1','SH_'+p),t)
        if n=='D':r=solve('SH_'+p,[(sel([l],'D','SH_'+p),100/2) for _,l in q],sel([('H8','H9','H10')[j]],'1','SH_'+p),t)
    J=r['J'];M=r['M'];v=J[M]
    return k,dict(R_uohm=round(r['P']/1e4*1e6,1),P100=round(r['P'],2),p99=round(float(np.percentile(v,99))),p999=round(float(np.percentile(v,99.9))),viamax=round(r['viamax'],2),nv=r['nv'],bad=r['bad'],vd=[round(1000*x,2) for x in r['vdrop']]),J
if __name__=='__main__':
    from multiprocessing import Pool
    ks=["V","G",("L",0),("L",1),("L",2),("H",1),("D",1),("H",2),("H",0),("D",0),("D",2)]
    with Pool(4) as P:R=P.map(job,ks,chunksize=1)
    for k,d,J in R:print(k,d)
    pickle.dump(R,open('/tmp/w13/run.pkl','wb'))
