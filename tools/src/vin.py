# Where Van Gogh's hair and beard grow, read off the painting. Coordinates are relative to the face centre C.
import numpy as np
ss=lambda a,b,t:(lambda q:q*q*(3-2*q))(np.clip((t-a)/(b-a),0,1))
def az(X,C): return np.degrees(np.arctan2(np.abs(X[...,0]),X[...,2]-(C[2]-.95)))
def hairline(X,C):     # height above which the scalp is covered: a widow's peak, thin temples, short sideburns
    return C[1]+np.interp(az(X,C),[0,16,34,48,60,69,76,82,90,100,112,135,180],[1.06,1.08,1.20,1.17,.92,.50,.06,-.10,.30,.02,-.36,-.62,-.72])
def beard(X,C,L):      # density 0..1; L = landmarks on the mesh
    a=az(X,C);nb=L[2][1]-C[1];ch=L[152][1]-C[1];m=(L[13][1]+L[14][1])/2-C[1];y=X[...,1]-C[1]
    top=np.interp(a,[0,8,20,34,48,60,72,80,90],[nb-.05,nb-.055,nb-.07,m+.05,m+.04,m+.16,m+.52,m+.80,m+.7])
    low=np.interp(a,[0,40,70,95,110],[ch-.20,ch-.16,ch-.02,ch+.42,ch+.9])
    d=ss(-.04,.20,top-y)*ss(-.10,.10,y-low)*(1-ss(84,94,a))
    lw=.255;lip=np.exp(-((np.abs(X[...,0])/lw)**4+((y-(m-.045))/.085)**4))*(a<50)       # the lips stay bare
    soul=1-.45*np.exp(-((np.abs(X[...,0])-.17)/.07)**2-((y-(m-.17))/.05)**2)
    return d*(1-np.clip(lip*1.6,0,1))*soul
def ear(X,C,grow=1.0):  # 1 on and around the right ear, and on the smaller healed patch on the left
    grow=np.where(X[...,0]>0,grow*.58,grow*.86)
    q=((X[...,1]-C[1]-.10)/(.48*grow))**2+((X[...,2]-(C[2]-.97))/(.31*grow))**2
    return (1-ss(.85,1.25,q))*(np.abs(X[...,0])>.66)
