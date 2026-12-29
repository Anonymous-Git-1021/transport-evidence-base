import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams.update({'font.family':['Liberation Sans','DejaVu Sans'],'font.size':8,'axes.linewidth':0.8,
 'pdf.fonttype':42,'ps.fonttype':42,'mathtext.fontset':'custom','mathtext.rm':'Liberation Sans','hatch.linewidth':0.7})
DARK='#3a3a3a'; box=dict(boxstyle='round,pad=0.35',fc='white',ec='#999999',lw=0.8)
def clean(ax):
    ax.spines[['top','right']].set_visible(False)
def panel(fig,ax,l,title):
    p=ax.get_position()
    fig.text(p.x0-0.045,0.945,l,fontweight='bold',fontsize=11)
    fig.text(p.x0+p.width/2,0.875,title,ha='center',fontsize=9)
def save(fig,n):
    fig.savefig(n+'.png',dpi=600); fig.savefig(n+'.pdf'); plt.close(fig)

# Figure S1
fig=plt.figure(figsize=(7.4,3.9))
a=fig.add_axes([0.075,0.15,0.20,0.68]); b=fig.add_axes([0.385,0.15,0.23,0.68]); c=fig.add_axes([0.765,0.15,0.215,0.68])
for ax in (a,b,c): clean(ax)
a.bar([0],[0.50],0.6,color=DARK); a.bar([1],[0.25],0.6,color='white',ec='#222222',hatch='///')
for x,v in enumerate([0.50,0.25]): a.text(x,v+0.012,f'{v:.2f}',ha='center',va='bottom')
a.set_ylim(0,0.85); a.set_yticks([0,0.2,0.4,0.6]); a.set_xlim(-0.5,1.5)
a.set_xticks([0,1],['Declining\n(n = 25)','Growing\n(n = 25)']); a.set_ylabel('Median between-journal share')
a.text(0.53,0.95,'27 of 149 topics (18%) have\nopposite-sign within- and\nbetween-terms',transform=a.transAxes,ha='center',va='top',fontsize=6.5,bbox=box)
b.bar(0,-0.0162,0.6,color='white',ec='#222222',hatch='///')
b.bar(1,0.0093,0.6,bottom=-0.0162,color='#dddddd',ec='#222222',hatch='...')
b.bar(2,-0.0069,0.6,color=DARK)
b.axhline(0,color='black',lw=0.8)
for x,y,t in [(0,-0.0162,'−0.0162'),(1,-0.0162,'+0.0093'),(2,-0.0069,'−0.0069')]:
    b.text(x,y-0.0004,t,ha='center',va='top')
b.set_ylim(-0.0215,0.002); b.set_xlim(-0.5,2.5)
b.set_xticks([0,1,2],['Scale\nshift','Within-\njournal','Total']); b.set_ylabel('Change in share of high-exposure topics')
c.axvline(0,color='#222222',ls='--',lw=0.9)
c.plot(0.0676,1,'o',ms=8,color='#222222'); c.text(0.0676,1.09,'0.0676',ha='center',va='bottom')
c.errorbar((0.022+0.113)/2,0,xerr=(0.113-0.022)/2,fmt='none',ecolor='#222222',elinewidth=1.8,capsize=5,capthick=1.2)
c.text(0.0676,0.09,'0.022 – 0.113',ha='center',va='bottom')
c.set_ylim(-0.6,1.75); c.set_xlim(-0.01,0.13); c.set_xticks([0,0.05,0.10],['0.00','0.05','0.10'])
c.set_yticks([1,0],['Main\nspecification','Four other\nperiod pairs\n(range)'])
c.set_xlabel('Excess movement (JS divergence)\n(dashed line = permutation-null mean)')
c.text(0.54,0.97,'Name-risk variants retain 84–92%;\nID/name ratio ≈ 1.03 (3 yr vs 3 yr)',transform=c.transAxes,ha='center',va='top',fontsize=6.3,bbox=box)
panel(fig,a,'(a)','Journal-composition share'); panel(fig,b,'(b)','Exposure-share decomposition'); panel(fig,c,'(c)','Individual movement')
save(fig,'Figure_S1')

# Figure S3 (Table S23)
rows=['Venue','Within','Between','Entry','Exit']
cols=['A (planted adaptation)','E (planted cohort)','D (planted journal drift)']
V=[[-1.61,2.59,0.41],[0.79,4.43,1.26],[-0.32,0.46,0.08],[-0.64,9.85,2.03],[0.03,7.38,1.72]]
fig=plt.figure(figsize=(7.2,3.2)); ax=fig.add_axes([0.11,0.02,0.875,0.80])
ax.set_xlim(0,3); ax.set_ylim(5,0); ax.axis('off')
for i,r in enumerate(rows):
    ax.text(-0.04,i+0.5,r,ha='right',va='center')
    for j,v in enumerate(V[i]):
        neg=v<0; g=0.985-0.76*max(v,0)/9.85
        ax.add_patch(plt.Rectangle((j+0.012,i+0.03),0.976,0.94,fc='white' if neg else (g,g,g),
                     ec='#aaaaaa' if neg else 'none',hatch='///' if neg else None,lw=0.7))
        ax.text(j+0.5,i+0.5,f'{v:+.2f}'.replace('-','−'),ha='center',va='center',fontweight='bold',
                color='white' if g<0.55 and not neg else '#222222',
                bbox=dict(fc='white',ec='none',pad=1.5) if neg else None)
for j,t in enumerate(cols): ax.text(j+0.5,-0.14,t,ha='center',va='bottom')
fig.text(0.548,0.93,r'Cross-response matrix (per unit dose, ×10$^{-4}$; hatched = negative response; simulator member 0)',ha='center',fontsize=8.5)
save(fig,'Figure_S3')
