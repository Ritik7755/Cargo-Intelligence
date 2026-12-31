"""Creates SYNTHETIC cargo risk data and empty image class folders."""
import os, numpy as np, pandas as pd
r = np.random.default_rng(42); n = 3000
pick = lambda v: r.choice(v, n)
df = pd.DataFrame({
 "category": pick(["electronics","glassware","food","machinery","textiles","chemicals"]),
 "weight_kg": r.uniform(1,500,n).round(1),
 "volume_m3": r.uniform(.01,4,n).round(2),  # length x width x height
 "packaging": pick(["carton","wooden_crate","plastic","pallet_wrap","drum"]),
 "distance_km": r.integers(10,3000,n),
 "handling": pick(["manual","forklift","crane","conveyor"]),
 "previous_damages": r.integers(0,6,n),
 "storage": pick(["dry","humid","cold","open_yard"])})
s = (df.category.isin(["glassware","electronics","chemicals"])*20 + df.weight_kg/25
     + df.volume_m3*2 + (df.packaging=="carton")*10 + df.distance_km/150
     + (df.handling=="manual")*10 + df.previous_damages*7
     + df.storage.isin(["humid","open_yard"])*12 + r.normal(0,5,n))
df["risk_level"] = pd.cut(s,[-999,45,70,999],labels=["Low","Medium","High"])
df.to_csv("risk_data.csv", index=False)
for c in "no_damage dented torn broken water crushed leakage other".split():
    os.makedirs(f"images/{c}", exist_ok=True)
print(df.risk_level.value_counts())
