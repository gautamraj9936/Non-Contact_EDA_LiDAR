import pandas as pd, numpy as np, sys
sess = sys.argv[1] if len(sys.argv) > 1 else "session_01"
eda = pd.read_csv(f"data/{sess}_eda_temp.csv")
lid = pd.read_csv(f"data/{sess}_lidar.csv")
t0 = max(eda.Timestamp.min(), lid.Timestamp.min())
t1 = min(eda.Timestamp.max(), lid.Timestamp.max())
g  = np.arange(t0, t1, 1/20)
m  = pd.DataFrame({"t": g - t0})
m["eda"]      = np.interp(g, eda.Timestamp, eda.EDA)
m["strength"] = np.interp(g, lid.Timestamp, lid.strength)
m["dist"]     = np.interp(g, lid.Timestamp, lid.dist)
m.to_csv(f"data/{sess}_merged_20hz.csv", index=False)
print("saved", len(m), "rows")