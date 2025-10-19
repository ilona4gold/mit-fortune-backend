import random
from datetime import date

COLORS = ["красный","оранжевый","жёлтый","зелёный","синий","фиолетовый","чёрный","белый"]

def roll_colors():
    a = random.choice(COLORS)
    b = random.choice(COLORS)
    return a, b

def moon_phase():
    diff = (date.today() - date(2001,1,1)).days
    lun = (diff / 29.53058867) % 1
    age = (lun if lun>=0 else lun+1) * 29.53058867
    if age < 1.84566:
        return {"key":"new", "text":"🌑 Новолуние: наблюдай, не торопи события."}
    if age < 5.53699:
        return {"key":"first", "text":"🌓 Первая четверть: время действовать."}
    if age < 13.91963:
        return {"key":"full", "text":"🌕 Полнолуние: многое прояснится."}
    if age < 21.30228:
        return {"key":"last", "text":"🌗 Последняя четверть: отсечь лишнее."}
    return {"key":"waning", "text":"🌘 Убывающая: отпускать и настраиваться."}