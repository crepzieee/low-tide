import numpy as np
from PIL import Image
R='/home/user/zuujis-cc0/'; O='/root/lowtide/web/a/'
def L(repo,n,k,s): return np.asarray(Image.open(f'{R}{repo}/{n}/1K-JPG/{n}_1K-JPG_{k}.jpg').convert('RGB').resize((s,s),Image.LANCZOS),np.float32)/255
# sand: normal x,y in red and green, height in blue, how pale the grains are in alpha
for out,repo,n in [('s_rip','ambientcg-materials-ground-3','Ground055S'),('s_trod','ambientcg-materials-ground-3','Ground054'),('s_shell','ambientcg-materials-ground-3','Ground060')]:
    s=1024 if out=='s_rip' else 768
    c=L(repo,n,'Color',s)**2.2; N=L(repo,n,'NormalGL',s); h=L(repo,n,'Displacement',s)[...,0]; ao=L(repo,n,'AmbientOcclusion',s)[...,0]
    l=c@np.array([.3,.55,.15]); m=l.mean(); a=np.clip(l/m*.5*(.5+.5*ao/ao.mean()),0,1); h=(h-np.percentile(h,1))/(np.percentile(h,99)-np.percentile(h,1)); h=np.clip(h,0,1)
    print(out,'tint',(c.mean((0,1))/m).round(3),'mean',m.round(3),'nstd',N[...,:2].std((0,1)).round(3),'hmean',h.mean().round(2), 'a std',a.std().round(3))
    Image.fromarray((np.dstack([N[...,0],N[...,1],h,np.maximum(a,2/255)])*255+.5).astype(np.uint8),'RGBA').save(O+out+'.webp',quality=90,method=6,exact=True)
for out,repo,n in [('g_moss','ambientcg-materials-ground-2','Ground037'),('g_turf','ambientcg-materials-grass','Grass004')]:
    c=L(repo,n,'Color',768); h=L(repo,n,'Displacement',768)[...,0]; h=np.clip((h-np.percentile(h,1))/(np.percentile(h,99)-np.percentile(h,1)),0,1); print(out,(c**2.2).mean((0,1)).round(3),h.mean().round(2))
    Image.fromarray((np.dstack([c,np.maximum(h,2/255)])*255+.5).astype(np.uint8),'RGBA').save(O+out+'.webp',quality=86,method=6,exact=True)
