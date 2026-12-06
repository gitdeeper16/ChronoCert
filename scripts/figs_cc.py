import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, numpy as np, json
from matplotlib.patches import FancyBboxPatch, Rectangle, FancyArrowPatch, Circle, Polygon
NAVY="#1f2a5a";INK="#1a1a2e";GREY="#667085";PAPER="#f8f5e8";CARD="#fffdf6";OCH="#b7791f";TEAL="#0f766e";RUST="#b4351f";GRN="#3b7d4f"
NT="#e2e7f3";OT="#f5e6c0";TT="#d3e8e3";RT="#f1d5cd";YT="#f8efb8";GT="#d9ecd6"
plt.rcParams.update({"font.family":"DejaVu Sans","mathtext.fontset":"dejavusans","axes.facecolor":CARD,"axes.edgecolor":"#b9b29a","axes.labelcolor":INK,"xtick.color":INK,"ytick.color":INK,"text.color":INK,"axes.titlesize":8.6,"axes.labelsize":8,"xtick.labelsize":7.4,"ytick.labelsize":7.4,"legend.fontsize":7.2,"legend.frameon":False})
MC=json.load(open("out/mc.json"));CS=json.load(open("out/chain_sizes.json"))
SEC={"financial":(10,3),"healthcare":(25,4),"government":(25,5),"e-commerce":(5,2),"infrastructure":(15,6),"education":(10,3)}
SCOL={"financial":"#2b6cb0","healthcare":RUST,"government":GRN,"e-commerce":OCH,"infrastructure":"#6b7280","education":"#7b4a9a"}
def fig(w,h,title=None):
    f=plt.figure(figsize=(w,h),dpi=200);f.patch.set_facecolor(PAPER)
    f.add_artist(Rectangle((0.004,0.004),0.992,0.992,transform=f.transFigure,fc="none",ec="#d8cfb4",lw=1))
    if title: f.text(0.5,0.965,title,ha="center",va="top",fontsize=11,fontweight="bold")
    return f
def canvas(w,h,title):
    f=plt.figure(figsize=(w,h),dpi=200);f.patch.set_facecolor(PAPER);ax=f.add_axes([0,0,1,1]);ax.set_xlim(0,w);ax.set_ylim(0,h);ax.axis("off")
    ax.add_patch(Rectangle((0.06,0.06),w-0.12,h-0.12,fc="none",ec="#d8cfb4",lw=1))
    ax.text(w/2,h-0.34,title,ha="center",va="center",fontsize=11.5,fontweight="bold");return f,ax
def box(ax,x,y,w,h,t="",fc=CARD,ec=NAVY,ls="-",fs=8,fw="normal",tc=INK,lw=1.2):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle="round,pad=0,rounding_size=0.07",fc=fc,ec=ec,lw=lw,ls=ls))
    if t: ax.text(x+w/2,y+h/2,t,ha="center",va="center",fontsize=fs,fontweight=fw,color=tc,linespacing=1.3)
def arrow(ax,a,b,c=NAVY,ls="-",lw=1.4,ms=12):
    ax.add_patch(FancyArrowPatch(a,b,arrowstyle="-|>",mutation_scale=ms,color=c,lw=lw,ls=ls,shrinkA=0,shrinkB=0))
def note(ax,x,y,t,fs=7.5,c=GREY,ha="center",st="normal",fw="normal",va="center"):
    ax.text(x,y,t,ha=ha,va=va,fontsize=fs,color=c,style=st,fontweight=fw,linespacing=1.3)
def save(f,n): f.savefig(f"figs/{n}.png",facecolor=PAPER);plt.close(f)
def clean(ax,g="y"):
    for s in ("top","right"): ax.spines[s].set_visible(False)
    ax.grid(axis=g,color="#e6dfc9",lw=0.7);ax.set_axisbelow(True)
def tag(f,t): f.text(0.5,0.012,t,ha="center",va="bottom",fontsize=6.8,color=GREY,style="italic")

# ---- Fig 1 corrected Mosca, two axes
f=fig(7.4,4.1,"Corrected Mosca inequality: two exposure axes  [A]")
for k,(lab,seg,col,txt,res,rc) in enumerate((("Identity axis",0.25,NAVY,"T_cert = 0.25 y (90 days)","T_cert + X = 4.25 < 8  →  identity safe",TEAL),("HNDL axis",25,TEAL,"Y_data = 25 y","Y_data + X = 29 > 8  →  HNDL exposed",RUST))):
    ax=f.add_axes([0.14,0.56-k*0.40,0.82,0.27]);ax.set_xlim(0,32);ax.set_ylim(0,1);ax.set_yticks([]);clean(ax,"x")
    ax.axvspan(8,32,color=RT,alpha=0.75,lw=0);ax.axvline(8,color=RUST,ls="--",lw=1.6)
    ax.barh(0.62,4,left=0,height=0.22,color=OCH);ax.barh(0.62,seg,left=4,height=0.22,color=col)
    ax.text(2,0.62,"X = 4",ha="center",va="center",fontsize=7.2,color="white",fontweight="bold")
    ax.plot(4+seg,0.62,"o",color=INK,ms=6);ax.text(4+seg+0.5,0.28,res,fontsize=8.2,color=rc,fontweight="bold",va="center",ha="left" if k==0 else "right")
    if k==1: ax.text(4+seg/2+2,0.62,txt,ha="center",va="center",fontsize=7.4,color="white",fontweight="bold")
    else: ax.text(4.9,0.62,txt,fontsize=7.4,va="center",color=INK)
    ax.text(8.3,0.97,"Z = 8 (CRQC horizon)",fontsize=7.2,color=RUST,va="top")
    ax.text(-0.5,0.5,lab,rotation=90,ha="right",va="center",fontsize=8.4,fontweight="bold")
    if k==1: ax.set_xlabel("years from now (migration X, then protection period)")
f.text(0.14,0.905,"Hospital worked example: X = 4 y, Z = 8 y.  The bar is X followed by the lifetime that must stay safe.",fontsize=7.6,color=GREY)
tag(f,"Replaces the supplied Figure 1, whose identity-axis marker sat at about 11 years instead of 4.25.")
save(f,"c01_mosca")

# ---- Fig 2 chain bottleneck
f,ax=canvas(7.4,4.0,"Weakest link in a TLS certificate chain  [A]")
spec=[("Leaf","CN=example.com","ECDSA-P256","90 days",0.25,CARD,NAVY),("Intermediate","CN=Example CA","RSA-2048","5 years",5,RT,RUST),("Root (trust anchor)","CN=Example Root","RSA-4096","10 years",10,CARD,GREY)]
for i,(a,b,c,d,y,fc,ec) in enumerate(spec):
    x=0.35+i*2.4;box(ax,x,2.3,2.05,1.2,"",fc=fc,ec=ec,lw=2.2 if i==1 else 1.2,ls="--" if i==2 else "-")
    ax.text(x+1.025,3.28,a,ha="center",fontsize=9,fontweight="bold");ax.text(x+1.025,3.0,b,ha="center",fontsize=7.4,color=GREY);ax.text(x+1.025,2.76,c,ha="center",fontsize=7.4,color=GREY);ax.text(x+1.025,2.5,d,ha="center",fontsize=8)
    if i<2: arrow(ax,(x+2.07,2.9),(x+2.38,2.9))
for i,(y,lab) in enumerate(((0.25,"T = 0.25 y"),(5,"T = 5 y"),(10,"T = 10 y"))):
    x=0.35+i*2.4;w=2.05*min(y,10)/10
    ax.add_patch(Rectangle((x,1.55),max(w,0.03),0.28,fc=[NAVY,RUST,GREY][i],ec="none"));ax.add_patch(Rectangle((x,1.55),2.05,0.28,fc="none",ec="#b9b29a",lw=0.8));ax.text(x+1.025,1.38,lab,ha="center",fontsize=7.4)
box(ax,0.35,0.5,4.45,0.55,"Rule: weakest link = max(T_cert) over the certificates considered.\nDefault set: certificates a server sends (leaf and intermediates).",fc=RT,ec=RUST,fs=7.2)
box(ax,5.0,0.5,2.05,0.55,"The root is reported\nseparately: 10 y > 5 y",fc=OT,ec=OCH,fs=7.2)
note(ax,3.7,0.22,"Supplied figure highlighted the intermediate while stating max(T_cert); with the root included the maximum is the root.",fs=6.6)
save(f,"c02_chain")

# ---- Fig 3 sector exposure
f=fig(7.4,3.7,"Y_data + X against the horizon Z, by sector  [I]")
ax=f.add_axes([0.08,0.16,0.62,0.68]);names=list(SEC);x=np.arange(6)
ax.bar(x,[SEC[n][1] for n in names],0.55,color=OCH,label="X (migration)");ax.bar(x,[SEC[n][0] for n in names],0.55,bottom=[SEC[n][1] for n in names],color=TEAL,label="Y_data (shelf-life)")
for i,n in enumerate(names): ax.text(i,SEC[n][0]+SEC[n][1]+0.6,"%d"%(SEC[n][0]+SEC[n][1]),ha="center",fontsize=7.6,fontweight="bold")
ax.axhline(8,color=RUST,ls="--",lw=1.6);ax.text(3.5,8.6,"Z = 8",color=RUST,fontsize=7.6,ha="center",bbox=dict(fc=CARD,ec="none",pad=1))
ax.set_xticks(x);ax.set_xticklabels([n.replace("infrastructure","infra-\nstructure").replace("e-commerce","e-com-\nmerce") for n in names],fontsize=7);ax.set_ylabel("years");ax.set_ylim(0,34);clean(ax);ax.legend(loc="upper right")
ax2=f.add_axes([0.76,0.16,0.21,0.68]);ax2.axis("off");ax2.set_xlim(0,1);ax2.set_ylim(0,1)
ax2.text(0,1.0,"Margin Z − (Y + X)",fontsize=7.8,fontweight="bold",va="top")
for i,n in enumerate(sorted(names,key=lambda n:8-sum(SEC[n]))):
    m=8-sum(SEC[n]);ax2.text(0,0.9-i*0.085,n,fontsize=7.4,va="top");ax2.text(1,0.9-i*0.085,"%+d"%m,fontsize=7.4,ha="right",va="top",color=RUST if m<0 else TEAL,fontweight="bold")
ax2.text(0,0.0,"Identity axis is\nnegligible at\nT = 0.25 y.\nValues are\nassumptions.",fontsize=6.8,color=GREY,va="bottom")
tag(f,"Supplied Figure 3 compared Y_data alone with Z (dashed line at about 7.7) and omitted X.")
save(f,"c03_sector")

# ---- Fig 4 wire-size inflation (measured)
f=fig(7.4,3.9,"Wire-size inflation: classical chains to ML-DSA  [M]")
ax=f.add_axes([0.075,0.2,0.56,0.64]);order=["ECDSA-P256","RSA-2048","RSA-4096","mixed (ECDSA / RSA-2048 / RSA-4096)","ML-DSA-44","ML-DSA-65","ML-DSA-87"];lab=["ECDSA\nP-256","RSA-\n2048","RSA-\n4096","mixed","ML-DSA\n-44","ML-DSA\n-65","ML-DSA\n-87"]
x=np.arange(7);w2=[CS[k]["wire2"]/1000 for k in order];c3=[CS[k]["chain3"]/1000 for k in order]
ax.bar(x-0.19,w2,0.36,color=[NAVY]*4+[RUST]*3,alpha=0.6,label="sent: leaf + intermediate");ax.bar(x+0.19,c3,0.36,color=[NAVY]*4+[RUST]*3,label="three certificates")
for i,v in enumerate(c3): ax.text(i+0.19,v+0.3,"%.1f"%v,ha="center",fontsize=6.6)
ax.axhline(14.48,color=RUST,ls="--",lw=1.2);ax.text(0.0,14.9,"IW10 = 14,480 B",fontsize=6.8,color=RUST);ax.axhline(7.2,color=OCH,ls="--",lw=1.2);ax.text(0.0,7.6,"QUIC budget 7,200 B",fontsize=6.8,color=OCH)
ax.set_xticks(x);ax.set_xticklabels(lab,fontsize=6.8);ax.set_ylabel("DER bytes (kB)");ax.set_ylim(0,26);clean(ax);ax.legend(loc="upper left",bbox_to_anchor=(0.0,0.9),fontsize=6.8)
ax=f.add_axes([0.72,0.2,0.26,0.64]);base=["ECDSA-P256","RSA-2048","RSA-4096","mixed (ECDSA / RSA-2048 / RSA-4096)"];infl=[100*(CS["ML-DSA-65"]["chain3"]/CS[k]["chain3"]-1) for k in base]
ax.barh(range(4)[::-1],infl,color=RUST,height=0.55)
for i,v in enumerate(infl): ax.text(v+10,3-i,"+%d%%"%round(v),va="center",fontsize=7.2)
ax.set_yticks(range(4)[::-1]);ax.set_yticklabels(["vs ECDSA","vs RSA-2048","vs RSA-4096","vs mixed"],fontsize=7);ax.set_xlim(0,1250);ax.set_xlabel("ML-DSA-65, 3 certs");clean(ax,"x")
tag(f,"Synthetic chains with realistic extensions and no SCTs; real chains are larger. Supplied +3768 / +587 / +407% used mismatched baselines.")
save(f,"c04_wire")

# ---- Fig 5 risk matrix (excess form)
f=fig(7.4,4.6,"Risk matrix: identity excess versus HNDL excess  [A, I]")
ax=f.add_axes([0.09,0.14,0.66,0.74]);ax.set_xlim(-9,6);ax.set_ylim(-9,32)
for (x0,x1,y0,y1,c,t) in ((-9,0,-9,0,GT,"Safe"),(-9,0,0,32,OT,"HNDL only"),(0,6,-9,0,YT,"Identity only"),(0,6,0,32,RT,"Both exposed")):
    ax.add_patch(Rectangle((x0,y0),x1-x0,y1-y0,fc=c,ec="none"));ax.text((x0+x1)/2 if x1-x0>8 else x0+0.2,y1-1 if y1>0 else y1-1.2,t,fontsize=8.6,fontweight="bold",va="top",ha="center" if x1-x0>8 else "left",color=INK) if t!="Safe" else ax.text(-8.7,-0.7,t,fontsize=8.6,fontweight="bold",va="top")
ax.axhline(0,color=INK,lw=1.1);ax.axvline(0,color=INK,lw=1.1)
for n,(y,xm) in SEC.items():
    for T,hol in ((0.25,True),(5,False)):
        xx=T+xm-8;yy=y+xm-8;ax.plot(xx,yy,"o",ms=7.2,mfc="none" if hol else SCOL[n],mec=SCOL[n],mew=1.6,zorder=4)
    ax.annotate("",(5+xm-8,y+xm-8),(0.25+xm-8,y+xm-8),arrowprops=dict(arrowstyle="->",color=SCOL[n],lw=0.9,alpha=0.7))
ax.set_xlabel("T + X − Z  (years; > 0 means identity exposed)");ax.set_ylabel("Y_data + X − Z  (years; > 0 means HNDL exposed)")
ax.plot([],[],"o",mfc="none",mec=GREY,label="leaf only (0.25 y)");ax.plot([],[],"o",color=GREY,label="weakest link (5 y)");ax.legend(loc="upper right",fontsize=6.8,bbox_to_anchor=(1.0,0.40))
ax2=f.add_axes([0.78,0.14,0.2,0.74]);ax2.axis("off");ax2.set_xlim(0,1);ax2.set_ylim(0,1)
for i,n in enumerate(SEC): ax2.plot(0.04,0.93-i*0.07,"o",color=SCOL[n],ms=6);ax2.text(0.12,0.93-i*0.07,n,fontsize=7.4,va="center")
ax2.text(0,0.46,"Boundaries are the lines\nx = 0 and y = 0 for every\nsector, because X is\nsubtracted from both axes.\nWith one X = 4 and Z = 8 they\nreduce to T = 4 and Y = 4.",fontsize=6.9,color=GREY,va="top")
tag(f,"Supplied Figure 5 drew thresholds at T = 5 and Y = 15, which match neither X = 4 and Z = 8 nor any sector parameters.")
save(f,"c05_risk")

# ---- Fig 6 pipeline
f,ax=canvas(7.4,3.1,"ChronoCert analysis pipeline  [A]")
st=[("scan","fetch chain","scan_host()"),("chain","analyse chain","analyze_chain()"),("mosca","exposure axes","exposure()"),("classify","risk label","classify()"),("report","JSON output","report()")]
for i,(a,b,c) in enumerate(st):
    x=0.55+i*1.38;box(ax,x,1.15,1.15,1.05,"",fc=CARD);ax.text(x+0.575,1.95,a,ha="center",fontsize=9.4,fontweight="bold",color=NAVY);ax.text(x+0.575,1.6,b,ha="center",fontsize=7.3);ax.text(x+0.575,1.32,c,ha="center",fontsize=6.6,family="DejaVu Sans Mono",color=GREY)
    if i<4: arrow(ax,(x+1.17,1.67),(x+1.36,1.67),c=TEAL)
ax.text(0.25,1.67,"host:port\nor PEM",ha="right",fontsize=6.8) if False else None
note(ax,3.7,0.62,"Input: host:port or a PEM bundle.  Output: risk report (JSON).  Observes certificate metadata only:\nno key-exchange probe, no latency, no revocation check.",fs=7)
note(ax,3.7,2.55,"Sector profile (Y_data, X) and Z are inputs, not observations.",fs=7,c=RUST)
save(f,"c06_pipeline")

# ---- Fig 7 lifetime landmarks
f=fig(7.4,3.6,"Certificate lifetime landmarks and the CA/B Forum schedule  [C]")
ax=f.add_axes([0.06,0.2,0.9,0.56]);ax.set_xscale("log");ax.set_xlim(30,5500);ax.set_ylim(0,1);ax.set_yticks([]);clean(ax,"x")
for sp in ("left",): ax.spines[sp].set_visible(False)
lm=[(47,"47 d\nMar 2029",TEAL,0.45),(100,"100 d\nMar 2027",TEAL,0.62),(200,"200 d\nMar 2026",TEAL,0.45),(398,"398 d\nbefore Mar 2026",GREY,0.8),(90,"90 d\nLet's Encrypt",OCH,0.92),(1825,"5 y\nintermediate CA\n(typical)",RUST,0.55),(3650,"10 y\nroot / CA\n(typical)",NAVY,0.55)]
for d,t,c,y in lm:
    ax.axvline(d,color=c,lw=1.6,ymax=0.7);ax.text(d,y,t,ha="center",va="center",fontsize=6.9,color=c,fontweight="bold",bbox=dict(fc=PAPER,ec="none",pad=1))
ax.axvspan(47,398,ymax=0.13,color=TEAL,alpha=0.25);ax.text(140,0.06,"leaf certificate maximum validity: 398 d → 200 → 100 → 47 d",fontsize=6.8,color=TEAL,ha="center")
ax.set_xlabel("certificate lifetime (days, log scale)")
tag(f,"Policy landmarks only. The supplied Tranco histogram is not reproduced: no scan was possible and its data source is unknown.")
save(f,"c07_landmarks")

# ---- Fig 8 architecture
f,ax=canvas(7.4,5.3,"ChronoCert system architecture  [A]")
rows=[("CLI","chronocert scan / chain / report",3.9),("Pipeline","orchestrates scan → chain → mosca → classify → report",3.2)]
for t,s,y in rows: box(ax,0.4,y,6.6,0.62,"",fc=CARD);ax.text(3.7,y+0.43,t,ha="center",fontsize=8.6,fontweight="bold");ax.text(3.7,y+0.19,s,ha="center",fontsize=7.2,color=GREY)
arrow(ax,(3.7,3.9),(3.7,3.82),c=TEAL);arrow(ax,(3.7,3.2),(3.7,3.05),c=TEAL)
box(ax,0.4,1.55,6.6,1.5,"",fc=NT,ec=NAVY);ax.text(0.55,2.95,"Analysis modules",fontsize=8,fontweight="bold",va="top")
mods=[("scanner","fetch chain"),("chain","weakest link"),("mosca","two axes"),("sectors","Y_data, X"),("classifier","risk label"),("wire_size","ML-DSA bytes")]
for i,(a,b) in enumerate(mods):
    x=0.55+i*1.09;box(ax,x,1.7,1.0,0.82,"",fc=CARD,ec=RUST);ax.text(x+0.5,2.25,a,ha="center",fontsize=7.4,fontweight="bold",color=RUST,family="DejaVu Sans Mono");ax.text(x+0.5,1.95,b,ha="center",fontsize=6.5)
arrow(ax,(3.7,1.55),(3.7,1.37),c=TEAL)
box(ax,0.4,0.78,6.6,0.58,"",fc=CARD);ax.text(3.7,1.2,"Output",ha="center",fontsize=8.4,fontweight="bold");ax.text(3.7,0.94,"JSON report (HTML renderer planned, not in v0.1.0)",ha="center",fontsize=7.2,color=GREY)
note(ax,3.7,0.46,"Data: sectors.py (assumptions), generated test chains, optional host list. Not shipped: Tranco list, CT data.",fs=6.9)
save(f,"c08_arch")

# ---- Fig 9 Z sensitivity
f=fig(7.4,3.9,"Sensitivity of exposure to the CRQC horizon Z  [I]")
ax=f.add_axes([0.08,0.17,0.6,0.68]);Zg=np.array(MC["z_grid"])
for n in SEC:
    c=np.array(MC["curves_mean"][n])[:,2]*100;ax.plot(Zg,c,color=SCOL[n],lw=1.8,label=n)
ax.axvspan(7,9,color="#d8d4c4",alpha=0.55,lw=0);ax.axvline(8,color=RUST,ls="--",lw=1.6);ax.text(8.1,14,"Z = 8",color=RUST,fontsize=7.4)
ax.set_xlabel("CRQC horizon Z (years)");ax.set_ylabel("share of synthetic organisations exposed (%)");ax.set_ylim(-3,104);ax.set_xlim(5,15);clean(ax);ax.legend(loc="lower left",fontsize=6.4,bbox_to_anchor=(0.0,0.0),ncol=2,columnspacing=0.8,handlelength=1.2)
ax=f.add_axes([0.76,0.17,0.21,0.68]);Zi=np.arange(5,16);cnt=[sum(1 for s,(y,x) in SEC.items() if y+x>z) for z in Zi]
ax.step(Zi,cnt,where="mid",color=NAVY,lw=2);ax.plot([8],[cnt[3]],"o",color=RUST);ax.set_ylim(0,6.6);ax.set_xlabel("Z");ax.set_ylabel("sectors exposed (of 6)");ax.set_yticks(range(7));clean(ax);ax.text(8.4,cnt[3]+0.35,"%d / 6 at Z = 8"%cnt[3],fontsize=7,color=RUST)
tag(f,"Left: 10 seeds × 10,000 synthetic organisations per sector, priors in Section 7. Right: deterministic profile values. 4 / 6 never occurs; 6 → 5 → 3.")
save(f,"c09_sens")

# ---- Fig 10 migration priority
f=fig(7.4,4.1,"Migration priority: Mosca margin of the data axis versus the CA chain  [A, I]")
ax=f.add_axes([0.09,0.15,0.6,0.72]);ax.set_xlim(-26,5);ax.set_ylim(-5,3)
for (x0,x1,y0,y1,c,t,tx,ty) in ((-26,0,-5,0,RT,"Urgent: both exposed",-25.5,-4.2),(-26,0,0,3,OT,"HNDL exposed, chain OK",-25.5,2.6),(0,5,-5,0,YT,"Identity only",0.3,-0.4),(0,5,0,3,GT,"Safe",0.3,2.6)):
    ax.add_patch(Rectangle((x0,y0),x1-x0,y1-y0,fc=c,ec="none"));ax.text(tx,ty,t,fontsize=8,fontweight="bold",va="top")
ax.axhline(0,color=INK,lw=1);ax.axvline(0,color=INK,lw=1)
offs={"financial":(8,14),"education":(8,-16),"government":(10,-16),"healthcare":(30,10),"infrastructure":(0,14),"e-commerce":(-6,-18)}
rk=sorted(SEC,key=lambda n:(8-sum(SEC[n]),8-(5+SEC[n][1])))
for n,(y,x) in SEC.items():
    m=8-(y+x);mi=8-(5+x);ax.plot(m,mi,"o",ms=9,color=SCOL[n],zorder=4);ax.annotate(n,(m,mi),textcoords="offset points",xytext=offs[n],fontsize=7.4,ha="center")
ax.set_xlabel("Mosca margin of the data axis, Z − (Y_data + X)  (years)");ax.set_ylabel("chain margin, Z − (T_weak + X), T_weak = 5 y");
ax2=f.add_axes([0.73,0.15,0.25,0.72]);ax2.axis("off");ax2.set_xlim(0,1);ax2.set_ylim(0,1);ax2.text(0,0.97,"Priority (most negative\nfirst)",fontsize=7.8,fontweight="bold",va="top")
for i,n in enumerate(rk): ax2.text(0,0.8-i*0.09,"%d. %s"%(i+1,n),fontsize=7.6,va="top");ax2.text(1,0.8-i*0.09,"%+d"%(8-sum(SEC[n])),fontsize=7.6,va="top",ha="right",color=RUST if 8-sum(SEC[n])<0 else TEAL)
ax2.text(0,0.22,"Financial and education tie\n(Y + X = 13 for both); the\norder shown is a tie-break.\nThe ranking follows the\nassumed X, not a measurement.",fontsize=6.8,color=GREY,va="top")
tag(f,"Supplied Figure 10 placed 'positive margin' in the negative region and named regions inconsistently with its own axis.")
save(f,"c10_priority")

# ---- Fig 11 handshake budget
f=fig(7.4,3.9,"Handshake budget impact: bytes sent by the server versus limits  [M, C]")
ax=f.add_axes([0.2,0.15,0.77,0.7]);names=order;vals=[CS[k]["wire2"] for k in names];lb=["ECDSA-P256","RSA-2048","RSA-4096","mixed","ML-DSA-44","ML-DSA-65","ML-DSA-87"]
y=np.arange(7)[::-1];ax.barh(y,vals,color=[NAVY]*4+[RUST]*3,height=0.6)
for yy,v in zip(y,vals): ax.text(v+250,yy,"{:,} B".format(v),va="center",fontsize=7)
for xv,t,c,yy in ((1200,"1,200 B",GREY,7.2),(1500,"1,500 B",GREY,7.7),(3600,"3,600 B",OCH,7.2),(7200,"7,200 B",OCH,7.7),(14480,"14,480 B",RUST,7.2)):
    ax.axvline(xv,color=c,ls="--",lw=1);ax.text(xv+120,yy,t,fontsize=6.4,color=c,va="center")
ax.set_yticks(y);ax.set_yticklabels(lb);ax.set_xlim(0,17500);ax.set_ylim(-0.6,8.1);ax.set_xlabel("leaf + intermediate certificates, DER bytes (excludes the rest of the handshake)");clean(ax,"x")
tag(f,"Limits: 1,200 QUIC Initial; 1,500 MTU; 3,600 classical and 7,200 hybrid QUIC budgets; 14,480 IW10. Supplied Figure 11 placed MTU below 1,200 B.")
save(f,"c11_budget")

# ---- Fig 12 stability
f=fig(7.4,4.0,"Stability of exposure rates across seeds and sample sizes  [I]")
ax=f.add_axes([0.08,0.17,0.46,0.68]);names=list(SEC);data=[MC["seed_rates_z8"][n] for n in names]
bp=ax.boxplot(data,patch_artist=True,widths=0.55,medianprops=dict(color=INK,lw=1.4),whis=(0,100))
for p,n in zip(bp["boxes"],names): p.set_facecolor(SCOL[n]);p.set_alpha(0.6)
ax.set_xticklabels([n.replace("infrastructure","infra-\nstructure").replace("e-commerce","e-com-\nmerce") for n in names],fontsize=6.6);ax.set_ylabel("exposed at Z = 8 (%), 10 seeds");ax.set_ylim(50,101);clean(ax)
ax=f.add_axes([0.62,0.17,0.35,0.68]);cw=MC["ci_width_vs_n"];ns=[int(k) for k in cw];ax.plot(ns,[cw[k]["width_pp"] for k in cw],"o-",color=NAVY,label="bootstrap, 4,000 resamples");ax.plot(ns,[cw[k]["binomial_width_pp"] for k in cw],"s--",color=OCH,ms=4,label="normal approximation")
ax.axhline(2,color=RUST,ls="--",lw=1.2);ax.text(330,2.4,"2 pp",color=RUST,fontsize=7.2);ax.set_xscale("log");ax.set_xlabel("organisations per sector");ax.set_ylabel("95% CI width (pp), rate near 50%");clean(ax);ax.legend(loc="upper right",fontsize=6.6)
ax.axvline(1667,color=GREY,ls=":",lw=1);ax.text(1750,9.5,"10,000 / 6",fontsize=6.4,color=GREY);ax.axvline(9604,color=TEAL,ls=":",lw=1);ax.text(5200,6.4,"9,604",fontsize=6.4,color=TEAL,rotation=90)
tag(f,"Seed spread is small because N = 10,000 synthetic organisations per seed. A CI below 2 pp needs about 9,604 per sector at a rate of 50%.")
save(f,"c12_stability")
print("ok")
