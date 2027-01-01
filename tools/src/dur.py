# Where Dürer's hair and beard grow, read off the self-portrait of 1500. Coordinates are relative to the face centre C.
import numpy as np
from vin import ss,az
def hairline(X,C):    # a high, rounded forehead; the hair then falls past the temples and covers the ears
    return C[1]+np.interp(az(X,C),[0,12,22,30,38,48,60,72,82,92,104,120,140,180],[1.10,1.09,1.03,.93,.78,.62,.46,.24,.02,.06,-.10,-.42,-.62,-.66])
def beard(X,C,L):     # density 0..1; L = landmarks on the mesh. Moustache, chin and a short beard along the jaw; the cheeks stay bare
    a=az(X,C);nb=L[2][1]-C[1];ch=L[152][1]-C[1];m=(L[13][1]+L[14][1])/2-C[1];y=X[...,1]-C[1];x=np.abs(X[...,0]);front=ss(-1.0,-.7,X[...,2]-C[2])
    mid=m+.125-.34*x*x-.35*np.clip(x-.24,0,1);mus=np.exp(-((y-mid)/(.048-.03*np.clip(x-.1,0,.5)))**4)*(1-ss(.30,.44,x))*(.75+.25*ss(.0,.05,x))   # thin under the nose, its ends sweeping down
    top=np.interp(a,[0,9,16,24,34,46,60,74,84],[m-.10,m-.11,m-.16,m-.13,m-.10,m-.03,m+.16,m+.46,m+.62])
    low=np.interp(a,[0,40,70,95],[ch-.17,ch-.13,ch+.05,ch+.5])
    jaw=ss(-.03,.13,top-y)*ss(-.06,.12,y-low)*(1-ss(78,92,a))*np.interp(a,[0,30,55,80],[1,1,.85,.45])
    lip=np.exp(-((x/.25)**4+((y-(m-.03))/.075)**4))
    soul=.7*np.exp(-((x/.105)**4+((y-(m-.195))/.055)**4))   # the tuft under the lip
    return np.maximum(np.maximum(.8*mus,jaw)*(1-np.clip(lip*1.6,0,1)),soul)*front
