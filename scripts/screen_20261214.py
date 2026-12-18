from pathlib import Path
import pandas as p
import sys
sys.stdout.reconfigure(encoding='utf-8')
root=Path(sys.argv[1])
out=Path(sys.argv[2])
out.mkdir(parents=True,exist_ok=False)
def read(k):
    return p.read_csv(root/(k+'.csv'),index_col=0)
x=read('v2026-12-14')
q=read('2026-09-30').reindex(x.index)
b=read('balance').reindex(x.index)
x.columns=['名称','行业','收盘','PE','PB','市值亿']
x.市值亿/=1e8
x['负债率']=b.DEBT_ASSET_RATIO
x['每股经营现金流']=q.MGJYXJJE
x['营收增长']=q.YSTZ
def inc(d):
    return read('i'+d).DEDUCT_PARENT_NETPROFIT.reindex(x.index)/1e8
a,h,c,k,last=[inc(d) for d in ['2026-09-30','2026-06-30','2025-09-30','2025-06-30','2025-12-31']]
x['前三季扣非亿']=a
x['上年同期亿']=c
x['Q3扣非亿']=a-h
x['去年Q3亿']=c-k
x['扣非增长%']=100*(a/c.where(c>0)-1)
x['滚动扣非PE']=x.市值亿/(a+last-c).where(a+last>c)
v=[read('v'+d).reindex(x.index) for d in ['2025-12-15','2024-12-16','2023-12-15','2022-12-15','2021-12-15']]
for col in ['PB','PE']:
    m=p.concat([z['PB_MRQ' if col=='PB' else 'PE_TTM'] for z in v],axis=1)
    m=m.where(m>0)
    x[col+'往年中位']=m.median(axis=1).where(m.count(axis=1)>=3)
y=[read(f'{i}-12-31').reindex(x.index) for i in range(2016,2026)]
profits=p.concat([z.PARENT_NETPROFIT/1e8 for z in y],axis=1)
x['历史年度最高归母亿']=profits.max(axis=1)
x['历史年度最低归母亿']=profits.min(axis=1)
x['近五年ROE中位']=p.concat([z.WEIGHTAVG_ROE for z in y[-5:]],axis=1).median(axis=1,skipna=False)
ok=~x.名称.str.contains('ST|退') & ~x.行业.fillna('').str.contains('银行|证券|保险|多元金融') & (x.负债率<70)&(x.每股经营现金流>0)&(x.PB>0)
cy=x.行业.fillna('').str.contains('钢铁|养殖|金属|煤炭|化工|光伏|航运|水泥|造纸|面板|能源|航空运输|化学|农化|建材|矿业|半导体|化纤|橡胶|玻璃|饲料')
up=(a>c)&(a-h>c-k)&(a-h>0)
quality=ok&(x.近五年ROE中位>=15)&(x['扣非增长%']>=20)&up&(x.营收增长>0)&(x.PE>0)&(x.PE<x.PE往年中位*.8)
growth=ok&(x.营收增长>=25)&(x['扣非增长%']>=30)&(a>=2)&(c>=1)&(h>k)&(c>k)&(a-h>1.2*(c-k))&(last>inc('2024-12-31'))&(inc('2024-12-31')>inc('2023-12-31'))&(inc('2023-12-31')>0)
cheap=ok&(x.PB<.8)&(x.PB<x.PB往年中位)&(x.负债率<60)&(a>0)
cycle=ok&cy&up&(profits.count(axis=1)>=8)&(profits.max(axis=1)>=5)&(profits.min(axis=1)<.2*profits.max(axis=1))&(a+last-c<.7*profits.max(axis=1))&(x.PB<3)
x.index.name='代码'
x['类别']=''
for tag,mask in [('资产折价',cheap),('周期修复',cycle),('质量折价',quality),('持续成长',growth)]:
    x.loc[mask,'类别']+=tag+' '
    print(tag,mask.sum())
selected=x[x.类别!=''].sort_values(['类别','市值亿'],ascending=[True,False])
for file,t in [('all',x),('list',selected),('overlap',selected[selected.类别.str.split().str.len()>1])]:
    t[['类别',*t.columns[:-1]]].to_csv(out/(file+'.csv'),encoding='utf-8-sig',float_format='%.3f')

# Historical GARP was evaluated on the three-decimal export.
data = p.read_csv(out / 'all.csv', index_col=0)
base = data.loc[
    data.滚动扣非PE.between(0, 20, inclusive='neither')
    & (data.上年同期亿 > 0) & (data['扣非增长%'] > 20)
].sort_values('市值亿', ascending=False)
refined = base.loc[
    (base.营收增长 > 20) & (base.每股经营现金流 > 0) & (base.近五年ROE中位 >= 15)
]
for name, frame in [('historical20', base), ('quality20', refined)]:
    frame.to_csv(out / (name + '.csv'), encoding='utf-8-sig')
    print(name, len(frame))
