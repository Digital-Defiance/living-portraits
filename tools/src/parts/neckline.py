# ---------- neckline
sh=jp(B['upperarm01.L']['head']);clav=jp(B['clavicle.L']['head']);print('shoulder',sh,'clav',clav,'C2',C2)
def neck_s(X):   # >0 = above neckline (skin), signed vertical-ish distance
    ax=np.abs(X[:,0]);fr=X[:,2]>.0
    yf=clav[1]-1.12+.55*np.clip(ax/1.15,0,2)**3.2     # front scoop
    yb=clav[1]-.35+.25*np.clip(ax/1.2,0,2)**3
    t=1/(1+np.exp(-(X[:,2]-.05)/.26));return X[:,1]-(yf*t+yb*(1-t)+3.4*.10*np.log1p(np.exp((ax-1.02)/.10)))
