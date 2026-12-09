import base64,json,os
from openai import OpenAI
from PIL import Image
import io
import numpy as np
def ask(prompt, photo=None):
    content=[{'type':'text','text':prompt}]
    if photo: content.append({'type':'image_url','image_url':{'url':'data:image/jpeg;base64,'+base64.b64encode(photo).decode()}})
    r=OpenAI().chat.completions.create(model=os.getenv('MOOD_MODEL','gpt-4o-mini'),messages=[{'role':'user','content':content}],response_format={'type':'json_object'})
    return json.loads(r.choices[0].message.content)
def analyze_image(photo, use_ai):
    if use_ai: return ask('사진의 색감, 밝기, 사물, 상황, 분위기를 관찰해 한국어 JSON으로 반환: keywords (문자열), category (문자열). 실제 감정은 단정하지 마.',photo)
    a=np.asarray(Image.open(io.BytesIO(photo)).convert('RGB').resize((64,64)),dtype=float)
    brightness=a.mean(); rgb=a.mean(axis=(0,1)); tone='따뜻한' if rgb[0]>rgb[2]+10 else '차가운' if rgb[2]>rgb[0]+10 else '중립적인'
    return {'keywords':f'{tone} 색감, '+('밝은' if brightness>150 else '어두운' if brightness<85 else '중간 밝기')+', 평범한 생활','category':'기타'}
