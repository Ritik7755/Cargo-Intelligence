import joblib, pandas as pd
from sklearn.compose import make_column_transformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder

df = pd.read_csv("risk_data.csv")
X, y = df.drop(columns="risk_level"), df.risk_level
a,b,c,d = train_test_split(X,y,test_size=.2,stratify=y,random_state=1)
pre = make_column_transformer((OneHotEncoder(handle_unknown="ignore"),
      ["category","packaging","handling","storage"]), remainder="passthrough")
m = make_pipeline(pre, RandomForestClassifier(200, random_state=1)).fit(a,c)
rep = classification_report(d, m.predict(b)); print(rep)
open("risk_report.txt","w").write("Data is synthetic.\n"+rep)
joblib.dump(m, "risk_model.pkl")
