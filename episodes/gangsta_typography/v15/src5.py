"which picture of each shot stands at film time t. Real speed = one new picture on every film frame; slow parts use true in-betweens"
import numpy as np
CUT=[1,39,94,128,183,241,319,369,434,526,563]
def q4(x):return round(x*2)/2 if x%1 else x
def pos(k,t):
    n=round(t*25);t=n/25;u=float(n)
    if k==3:
        if t<6.10:return min(150.,max(128.,u))
        if t<=6.56:return q4(np.interp(t,[6.10,6.40,6.56],[156,158,157]))
        return q4(np.interp(t,[6.56,7.6],[176,182]))
    if k=='laugh':return q4(min(168.75,161+max(0,t-8.90)*14))
    if k=='pac':return q4(np.interp(t,[21.6,22.9],[176,181]))
    if k=='cube':return min(88.,round(44+(t-21.7)*25))
    a,b=CUT[k],CUT[k+1]-1
    if k==1:b=88
    if k==2:a=98
    if k==4:return min(238.,max(184.,float(round(max(t,7.40)*25))))
    if k==5:return q4(np.interp(t,[10.96,12.96],[300,317.5]))
    if k==6 and t>14.2:return q4(np.interp(t,[14.2,15.0],[355,360.5]))
    if k==9 and t>21.64:return q4(np.interp(t,[21.64,23.0],[541,561.5]))
    if u<a+3:u=a+3*np.exp((u-a-3)/3.)
    if u>b-3:u=b-3*np.exp(-(u-b+3)/3.)
    return q4(min(b,max(a,u)))
WIN=[(0,0,1.8),(1,1.32,3.9),(2,3.34,5.24),(3,4.76,7.64),(4,7.1,9.0),('laugh',8.8,9.9),(5,10.96,12.98),(6,12.56,15.1),(7,14.6,17.44),(8,17.32,21.3),(9,20.86,23.0),('cube',21.5,23.),('pac',21.5,23.)]
def need():
    s=set()
    for k,a,b in WIN:
        for n in range(int(a*25)-1,int(b*25)+2):s.add(pos(k,n/25))
    return sorted(x for x in s if x%1)
