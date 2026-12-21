"""Hypothetical changes only. No label actually changed."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from gates import B,G,SAME,HEAVY,IDS,Z,Q,SITES,mix,count_orders
print('Counterfactual: remove In3 ONLY, keep U<=3 and all remaining b and c pairs')
print(count_orders(tuple(i for i in B if i!='In3')))
print('Then U<=3 applies to 21 pairs, b has 5 mandatory pairs and c still 3.')
# Smallest multiplier t>0 giving strict U=0 and b,c for score t*q*Z, both endpoints.
bounds=[]
for x,y in [(x,y) for x in G for y in B]+SAME+HEAVY:
    delta=Q[y]*Z[y]-Q[x]*Z[x]
    assert delta>0
    off=lambda s:max(mix(site,Q[s]) for site in SITES[Q[s]])
    bounds.append(((off(y)-off(x))/delta,x,y))
print('all multipliers strictly above this artificial bound suffice; limiting pair:',max(bounds))
