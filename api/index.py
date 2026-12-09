import os,base64,json,io
from fastapi import FastAPI,HTTPException
from PIL import Image
from tools.image_analysis import analyze_image,ask
from tools.rag_search import search_rag
from tools.data_analysis import analyze_data
from tools.chart import generate_chart
app=FastAPI()
E=['행복','설렘','만족','평온','일상','피곤','쓸쓸함','슬픔','불안']; S=dict(zip(E,[5,4,4,3,3,2,2,1,1]))
@app.post('/api/analyze')
def analyze(body:dict):
 try:
  photo=base64.b64decode(body['photo'].split(',')[1]); im=Image.open(io.BytesIO(photo)).convert('RGB'); im.thumbnail((1000,1000)); buf=io.BytesIO(); im.save(buf,format='JPEG'); photo=buf.getvalue()
  ai=bool(os.getenv('OPENAI_API_KEY')) and bool(body.get('consent')); f=analyze_image(photo,ai); a=search_rag(f['keywords'],'emotion_guide.md',3); e='일상'
  if ai: e=ask('검색 근거에 따라 추천 emotion JSON: '+json.dumps([f,a],ensure_ascii=False)).get('emotion','일상')
  if e not in E:e='일상'
  b=search_rag(e+' 작성 규칙','message_guide.md',3); msg=ask('검색 본문과 사진 특징을 반영한 한국어 한 문장 message JSON: '+json.dumps([f,a,b,e],ensure_ascii=False)).get('message','') if ai else f"{f['keywords'].split(',')[0]}으로 남겨 둔 오늘의 작은 순간도 소중하다."
  return dict(emotion=e,recommended=e,score=S[e],category=f['category'],message=msg,sources=a+b,features=f,mode='AI' if ai else '시연',logs=['analyze_image','search_rag'])
 except Exception as exc: raise HTTPException(400,'사진 분석 실패: '+type(exc).__name__)
@app.post('/api/report')
def report(body:dict):
 if not body:return {'empty':True}
 df,s=analyze_data(body); figs=generate_chart(df,s)
 return {'mean':float(s['mean']),'std':float(s['std']),'max':int(s['max']),'min':int(s['min']),'counts':len(df),'ratio':s['ratio'].to_dict(),'by_day':s['by_day'].to_dict(),'by_month':s['by_month'].to_dict(),'charts':[json.loads(f.to_json()) for f in figs],'logs':['analyze_data','generate_chart']}
from pathlib import Path
from fastapi.responses import HTMLResponse

@app.get("/", response_class=HTMLResponse)
def home():
    return (Path(__file__).resolve().parent.parent / "index.html").read_text(encoding="utf-8")
