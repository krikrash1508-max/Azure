import pandas as pd, numpy as np, matplotlib, matplotlib.ticker
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, r2_score, mean_squared_error
import sys
src, out = sys.argv[1], sys.argv[2]
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":10,"axes.spines.top":False,"axes.spines.right":False})
C="#3b5bdb"; C2="#e8590c"
df=pd.read_csv(src)
clean=df[(df.price<=1747936)&(df.sqft_living<=5102)&(df.bedrooms<=30)].copy()
# 1 price before/after
fig,ax=plt.subplots(1,2,figsize=(10,3.6))
ax[0].hist(df.price/1e6,bins=60,color=C); ax[0].set_title("price, raw data (n = 21,613)"); ax[0].set_xlabel("price, million $"); ax[0].set_ylabel("number of houses")
ax[0].axvline(1.747936,color=C2,ls="--",lw=1.2); ax[0].text(1.85,ax[0].get_ylim()[1]*0.8,"cut-off\n1.75 M $",color=C2,fontsize=9)
ax[1].hist(clean.price/1e6,bins=60,color=C); ax[1].set_title("price, after outlier removal (n = 21,192)"); ax[1].set_xlabel("price, million $")
fig.tight_layout(); fig.savefig(out+"/fig_price_hist.png",dpi=200); plt.close()
# 2 feature histograms
feats=[("sqft_living","sqft"),("sqft_lot","sqft (log scale)"),("bedrooms",""),("bathrooms",""),("grade","1–13"),("condition","1–5"),("yr_built","year"),("view","0–4"),("floors","")]
fig,axs=plt.subplots(3,3,figsize=(10,8))
for a,(f,lab) in zip(axs.flat,feats):
    v=df[f]
    if f=="sqft_lot": a.hist(np.log10(v),bins=50,color=C); a.set_xlabel("log10 "+f)
    elif v.nunique()<15: vc=v.value_counts().sort_index(); a.bar(vc.index.astype(str),vc.values,color=C); a.tick_params(axis='x',labelsize=7)
    else: a.hist(v,bins=50,color=C); a.set_xlabel(lab); a.xaxis.set_major_locator(matplotlib.ticker.MaxNLocator(5))
    a.set_title(f)
fig.tight_layout(); fig.savefig(out+"/fig_features_hist.png",dpi=200); plt.close()
# 3 correlation
num=df.drop(columns=["id","date","zipcode"]); r=num.corr()["price"].drop("price").sort_values()
fig,ax=plt.subplots(figsize=(8,5)); ax.barh(r.index,r.values,color=[C if x>=0.3 else "#adb5bd" for x in r.values])
for i,x in enumerate(r.values): ax.text(x+0.01,i,f"{x:.2f}",va="center",fontsize=8)
ax.set_xlabel("Pearson r with price"); ax.set_xlim(0,0.8); fig.tight_layout(); fig.savefig(out+"/fig_correlation.png",dpi=200); plt.close()
# 4 model replica
d=clean.drop(columns=["id","date","sqft_above","sqft_basement"]).copy()
d["age"]=d.yr_built-2026; d=d.drop(columns=["yr_built"])
d=pd.get_dummies(d,columns=["zipcode"],drop_first=True,dtype=float)
X=d.drop(columns=["price"]); y=d.price
Xtr,Xte,ytr,yte=train_test_split(X,y,test_size=0.25,random_state=123)
m=LinearRegression().fit(Xtr,ytr); p=m.predict(Xte)
print("replica MAE",mean_absolute_error(yte,p),"RMSE",mean_squared_error(yte,p)**.5,"R2",r2_score(yte,p),"neg",(p<0).sum(),"min",p.min())
coef=pd.Series(m.coef_,X.columns); print(coef[[c for c in X.columns if not c.startswith("zipcode")]].round(1).to_string())
z=coef[[c for c in X.columns if c.startswith("zipcode")]].sort_values(); print("zip min",z.head(2).round(0).to_dict(),"zip max",z.tail(2).round(0).to_dict())
res=yte-p; bins=pd.cut(yte,[0,300e3,500e3,750e3,1e6,2e6]); print(res.abs().groupby(bins).mean().round(0).to_string()); print(res.groupby(bins).mean().round(0).to_string())
fig,ax=plt.subplots(figsize=(6,5.5)); ax.scatter(yte/1e6,p/1e6,s=3,alpha=.3,color=C)
ax.plot([0,1.8],[0,1.8],color=C2,lw=1.2,label="perfect prediction"); ax.axhline(0,color="#868e96",lw=.8)
ax.set_xlabel("real price, million $"); ax.set_ylabel("predicted price, million $"); ax.legend(frameon=False)
fig.tight_layout(); fig.savefig(out+"/fig_pred_vs_real.png",dpi=200); plt.close()
