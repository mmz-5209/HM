# 负荷预测（简易版，可替换LSTM）
import numpy as np
import random
def predict_station_load(station_id:int, hour:int):
    base = 0.3 + random.random()*0.6
    if 8<=hour<=12 or 17<=hour<=21:
        base +=0.2
    base = min(base,1.0)
    if base <0.4:
        level="green"
    elif base<0.7:
        level="yellow"
    else:
        level="red"
    return {"load":round(base,2),"level":level}
