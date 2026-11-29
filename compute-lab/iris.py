import json, os, time
from pathlib import Path
from datetime import datetime, timezone
import sklearn
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix
from collections import Counter

base=Path("compute-lab")
req=json.loads((base/"iris-request.json").read_text())
assert req == {"request_id":"iris-001","operation":"iris_logistic_regression","random_state":42,"test_size":0.2}
t=time.perf_counter_ns()
X,y=load_iris(return_X_y=True)
data=load_iris()
Xtr,Xte,ytr,yte=train_test_split(X,y,test_size=req["test_size"],random_state=req["random_state"],stratify=y)
model=make_pipeline(StandardScaler(),LogisticRegression(max_iter=1000,random_state=42))
model.fit(Xtr,ytr)
pred=model.predict(Xte)
cm=confusion_matrix(yte,pred,labels=[0,1,2])
assert X.shape==(150,4) and list(cm.sum(axis=1))==[10,10,10]
payload=dict(ok=True,request=req,sklearn_version=sklearn.__version__,dataset="sklearn.datasets.load_iris",shape=list(X.shape),feature_names=data.feature_names,target_names=data.target_names.tolist(),class_counts=[int((y==i).sum()) for i in range(3)],train_count=len(ytr),test_count=len(yte),model="StandardScaler + LogisticRegression",accuracy=float(accuracy_score(yte,pred)),confusion_matrix=cm.tolist(),actual=yte.tolist(),predicted=pred.tolist(),elapsed_ns=time.perf_counter_ns()-t,executed_at=datetime.now(timezone.utc).isoformat(),github_actions=os.getenv("GITHUB_ACTIONS")=="true",run_id=os.getenv("GITHUB_RUN_ID"),commit=os.getenv("GITHUB_SHA"))
out=base/"results"/"iris-001.json"
out.parent.mkdir(exist_ok=True)
out.write_text(json.dumps(payload,indent=2)+"\n")
print(json.dumps(payload))
