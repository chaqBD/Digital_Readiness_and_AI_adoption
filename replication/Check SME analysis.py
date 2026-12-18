"""Independent reproduction of the country comparisons, manuscript models and notebook checks.
Unzip first. Run this file with Python 3, pandas, NumPy and SciPy. No network is required.
"""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import t, norm, ttest_rel
root=Path(__file__).resolve().parent
out=root/'Results'
out.mkdir(exist_ok=True)
def read(f): return pd.read_csv(root/(f+'.csv'),keep_default_na=False)
def save(d,f): d.to_csv(out/(f+'.csv'),index=False,float_format='%.12g')
countries=dict(zip('AT BE BG CY CZ DE DK EE EL ES FI FR HR HU IE IT LT LU LV MT NL PL PT RO SE SI SK'.split(),
                   'AUT BEL BGR CYP CZE DEU DNK EST GRC ESP FIN FRA HRV HUN IRL ITA LTU LUX LVA MLT NLD POL PRT ROU SWE SVN SVK'.split()))
years=[2021,2023,2024,2025]
keys='geo time size_emp nace_r2 indic_is unit freq'.split()
ai=read('AI use extract')
di=read('Digital intensity extract')
cc=read('Paid cloud extract')
for name,table in [('AI',ai),('intensity',di),('cloud',cc)]:
    prev=read('Earlier '+name+' extract')
    m=table.merge(prev,how='outer',on=keys,validate='1:1',indicator=True)
    assert (m._merge=='both').all() and m.value_x.eq(m.value_y).all() and m.flag_x.eq(m.flag_y).all()
    assert (table.nace_r2=='C10-S951_X_K').all() and (table.unit=='PC_ENT').all() and (table.freq=='A').all()
    print(name,len(m),'overlapping values and flags identical')
assert (ai.indic_is=='E_AI_TANY').all()
a=ai[ai.geo.isin(countries)].copy()
a['iso3']=a.geo.map(countries)
a['size_class']=a.size_emp.map({'10-49':'small','50-249':'medium'})
a['wave']=a.time
matched=a.merge(read('Earlier panel rates'),on=['iso3','size_class','wave'],how='outer',validate='1:1')
assert len(matched)==len(a)==216 and (matched.ai_use_pct==matched.value).all()
w=ai.pivot(index=['geo','time'],columns='size_emp',values='value').rename(columns={'10-49':'S','50-249':'M'})
assert w.shape==(112,2) and np.isfinite(w).all().all() and (w.M>0).all() and (w.M>w.S).all()
# Rates are reported to at most two decimals. Work in integer hundredths
# for comparisons so equal gaps cannot be misclassified by binary rounding.
hundredths=(100*w[['S','M']]).round().astype('int64')
assert np.allclose(w[['S','M']],hundredths/100,rtol=0,atol=1e-12)
w['G']=(hundredths.M-hundredths.S)/100
w['R']=w.S/w.M
eu=w.loc['EU27_2020'].copy()
w=w.drop(index='EU27_2020',level=0)
means=w.groupby('time').mean()
assert set(w.index.get_level_values(0))==set(countries) and eu.index.tolist()==years
agg=pd.concat([eu,means],keys=['Published EU rates','Equal country means'],names=['series','year'])
agg['ratio_of_rates']=agg.S/agg.M
print(agg.round(6).to_string()); save(agg.reset_index(),'Adoption by wave')
w1=w.reset_index().rename(columns={'time':'year','S':'small','M':'medium','G':'gap_abs','R':'gap_rel'})
w1['iso3']=w1.geo.map(countries)
def compare(frame,other,idx):
    z=read(other).set_index(idx).sort_index()
    x=frame.set_index(idx).sort_index().loc[:,z.columns]
    assert x.index.equals(z.index) and np.allclose(x,z,rtol=0,atol=.00005001)
compare(w1,'Notebook paired rates',['iso3','year'])
d=w.unstack('time')
d.columns=[f'{x}{y%100}' for x,y in d.columns]
d['iso3']=d.index.map(countries)
for target,source,year,indicator in [('D',di,2022,'E_DI4_GELO'),('V',di,2021,'E_DI3_GELO'),('C',cc,2021,'E_CC')]:
    s=source[(source.size_emp=='10-49')&(source.time==year)&(source.indic_is==indicator)].set_index('geo')
    assert s.index.is_unique
    d[target]=s.value/10
assert len(d)==27 and not d.isna().any().any()
windows={'full':('21','25'),'pre':('21','24'),'delta':('23','25'),'early':('23','24')}
summary=[]
for label,(start,end) in windows.items():
    def cents(field,yr):
        return (100*d[field+yr]).round().astype('int64')
    for field in 'SMG':
        d[label+field]=(cents(field,end)-cents(field,start))/100
    d[label+'R']=d['R'+end]-d['R'+start]
    # Cross multiplication avoids rounding either ratio before comparison.
    g=cents('G',end)-cents('G',start)
    r=cents('S',end)*cents('M',start)-cents('S',start)*cents('M',end)
    assert (np.sign(g)==np.sign(d[label+'G'])).all()
    assert (np.sign(r)==np.sign(d[label+'R'])).all()
    row=dict(start=2000+int(start),end=2000+int(end),countries=len(d),
             gap_wider=(g>0).sum(),gap_unchanged=(g==0).sum(),gap_narrower=(g<0).sum(),
             ratio_higher=(r>0).sum(),ratio_unchanged=(r==0).sum(),ratio_lower=(r<0).sum(),
             gap_wider_ratio_higher=((g>0)&(r>0)).sum(),
             gap_narrower_ratio_higher=((g<0)&(r>0)).sum())
    summary.append(row)
assert d.loc['RO','earlyG']==0
totals=pd.DataFrame(summary)
save(totals,'Changes by period')
print(totals.to_string(index=False))
flagged=sorted(a.loc[a.flag.str.contains('b') & (a.time>=2023),'geo'].unique())
d['break_flag']=d.index.isin(flagged)
save(d.reset_index(),'Country comparisons')
inp=pd.DataFrame(dict(iso3=d.iso3,gap_abs_2023=d.G23,gap_abs_2025=d.G25,gap_rel_2023=d.R23,gap_rel_2025=d.R25,
                  ai_small_2021=d.S21,d_gap_abs=d.deltaG,d_gap_rel=d.deltaR,dii_small_2022_v4=10*d.D,
                  dii_small_2021_v3=10*d.V,cloud_small_2021=10*d.C,readiness_per10=d.D,readiness_v3_per10=d.V))
compare(inp,'Notebook country inputs',['iso3'])
print('Breaks',flagged,'DII range/mean/SD',10*d.D.min(),10*d.D.max(),10*d.D.mean(),10*d.D.std(),'r cloud',d.D.corr(d.C))
for window in windows:
    g,r=d[window+'G'],d[window+'R']
    print(window,'wider, higher ratio, both:',sum(g>0),sum(r>0),sum((g>0)&(r>0)),
          'other G',list(d.index[g<=0]),'other R',list(d.index[r<=0]))
print('Paired checks for 2021 to 2025 (country means only)',*(ttest_rel(d[x+'25'],d[x+'21']) for x in 'GR'))
def fit(what,s,y,x='D',controls=()):
    # QR-based least squares. The second column always contains the focal predictor.
    X=np.column_stack([np.ones(len(s)),s[[x,*controls]].to_numpy()])
    v=s[y].to_numpy()
    n,k=X.shape
    assert np.linalg.matrix_rank(X)==k
    Q,T=np.linalg.qr(X,mode='reduced')
    A=np.linalg.solve(T,Q.T)
    b=A@v
    e=v-X@b
    h=np.sum(Q**2,axis=1)
    Z=A*(e/(1-h))
    se=np.sqrt((Z@Z.T)[1,1])
    h_t=t.ppf(.975,n-k)*se
    h_z=norm.ppf(.975)*se
    ck=e**2*h/(1-h)**2/(k*(e@e/(n-k)))
    row=dict(spec=what,outcome=y,predictor=x,adjust=' '.join(controls),n=n,df=n-k,coef=b[1],hc3=se,
             lo_t=b[1]-h_t,hi_t=b[1]+h_t,p_t=2*t.sf(abs(b[1]/se),n-k),r2=1-(e@e)/np.sum((v-v.mean())**2),
             ci_lo=b[1]-h_z,ci_hi=b[1]+h_z,p=2*norm.sf(abs(b[1]/se)))
    return row,pd.Series(ck,index=s.index)
rows=[]
cooks={}
for model in ['Main','R1','R2','R3','R4','R5','Both 2023 rates','Both 2021 rates','Cloud instead','2023 to 2024']:
    for y in 'GR':
        s=d
        z=()
        x='D'
        dep='delta'+y
        if model=='R1': z=(y+'23',)
        if model=='R2': z=('C',)
        if model=='R3': s=d.drop(flagged)
        if model=='R4': s=d.drop(cooks[y].idxmax())
        if model=='R5': x='V'
        if model=='Both 2023 rates': z=('S23','M23')
        if model=='Both 2021 rates': z=('S21','M21')
        if model=='Cloud instead': x='C'
        if model=='2023 to 2024': dep='early'+y
        row,c=fit(model,s,dep,x,z)
        rows.append(row)
        if model=='Main': cooks[y]=c
for y in 'SM': rows.append(fit('By size',d,'delta'+y)[0])
results=pd.DataFrame(rows)
ref=read('Notebook regression results')
for col in ['n','coef','ci_lo','ci_hi','p','r2']:
    np.testing.assert_allclose(results[col].to_numpy()[:12],ref[col],rtol=1e-9,atol=1e-12)
assert len(ref)==12
print('Verified all 12 fits against notebook exports, including normal intervals and p-values.')
print(results['spec outcome n coef hc3 lo_t hi_t p_t r2 p'.split()].round(7).to_string(index=False))
save(results,'Regression model estimates')
omits=[]
for y in 'GR':
    for country in d.index:
        row=fit('Single omission',d.drop(country),'delta'+y)[0]
        omits.append(dict(omitted=country,Cook=cooks[y][country],**row))
    print('Cook above 4/n for',y,cooks[y][cooks[y]>4/len(d)].to_dict())
loo=pd.DataFrame(omits)
save(loo,'Single country omissions')
print(loo.groupby('outcome')[['coef','p_t']].agg(['min','max']))
print(loo.loc[loo.p_t<.05,['outcome','omitted','coef','p_t']])
