import json,urllib.request as U,cv2,numpy as np,os
want={'grass':'leafy_grass','dirt':'stony_dirt_path','rock':'cliff_side','stone':'rustic_stone_wall','plaster':'clay_plaster','roof':'clay_roof_tiles_02','floor':'terracotta_floor_tiles','marble':'sandstone_brick_wall_01'}
def get(u):
    return U.urlopen(U.Request(u,headers={'User-Agent':'mona-lisa-3d build'})).read()
for k,a in want.items():
    f=json.loads(get('https://api.polyhaven.com/files/'+a))
    for m,key,s in(('Diffuse','d',1024),('nor_gl','n',512)):
        n=[x for x in f if x.lower()==m.lower()][0];im=cv2.imdecode(np.frombuffer(get(f[n]['1k']['jpg']['url']),np.uint8),1)
        cv2.imwrite(f'../tex/{k}_{key}.jpg',cv2.resize(im,(s,s),interpolation=cv2.INTER_AREA),[1,80])
im=cv2.imread('ref/mona_full.jpg');cv2.imwrite('../tex/painting.jpg',cv2.resize(im,(960,1430),interpolation=cv2.INTER_AREA),[1,86])
rows=[cv2.resize(cv2.imread(f'../tex/{k}_d.jpg'),(300,300)) for k in want];cv2.imwrite('build/tex.jpg',np.vstack([np.hstack(rows[:4]),np.hstack(rows[4:])]))
