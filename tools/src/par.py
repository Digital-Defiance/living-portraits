# Where Juan de Pareja's hair and beard grow, read off Velázquez's portrait. Coordinates are relative to the face centre C.
import numpy as np
from vin import ss,az
def hairline(X,C):    # a high, rounded hairline; hair full and low at the temples
    return C[1]+np.interp(az(X,C),[0,20,36,50,62,72,80,88,100,112,135,180],[1.02,1.05,1.00,.86,.62,.34,.18,.22,.02,-.30,-.55,-.62])
def beard(X,C,L):     # moustache and a pointed chin beard; the cheeks stay almost bare
    a=az(X,C);nb=L[2][1]-C[1];ch=L[152][1]-C[1];m=(L[13][1]+L[14][1])/2-C[1];y=X[...,1]-C[1];x=np.abs(X[...,0]);front=X[...,2]>C[2]-.75
    mus=np.exp(-((x/.34)**4+((y-(m+.085)+.30*x*x)/.055)**4))
    chin=ss(-.16,-.06,(m-.08)-y)*ss(-.16,.02,y-(ch-.14))*(1-ss(.30,.46,x+.25*np.clip((m-.1-y),0,1)))
    side=np.exp(-((x-.28)/.07)**4)*ss(ch-.05,ch+.1,y)*(1-ss(m+.02,m+.12,y))
    jaw=ss(30,50,a)*(1-ss(80,92,a))*ss(-.08,.06,y-(ch-.02))*(1-ss(0,.16,y-np.interp(a,[30,60,80],[ch+.16,ch+.34,ch+.75])))*.28
    lip=np.exp(-((x/.255)**4+((y-(m-.05))/.085)**4))
    return np.maximum.reduce([mus,chin,side*.9,jaw])*front*(1-np.clip(lip*1.6,0,1))
