#!/usr/bin/env python
# coding: utf-8

# In[ ]:


#0308 使用設定值做用藥提醒+轉馬達
from datetime import datetime, timedelta
import time
import os
import serial

# 定義Arduino參數以便向 Arduino 發送指令
COM_PORT = '/dev/cu.usbmodem14101'    
BAUD_RATES = 9600    
ser = serial.Serial(COM_PORT, BAUD_RATES)  
arduino = serial.Serial('/dev/cu.usbmodem14101', 9600)
time.sleep(2) # 等待 Arduino 初始化

# 設定值，你可以自行修改
morning_time = "08:00"
afternoon_time = "13:00"
evening_time = "18:00"
night_time = "23:00"

morning_medication = "Sedative, Vitamin, Calcium, Supplement"
afternoon_medication = "Antibioics, Pain reliever, cold medicine"
evening_medication = "Antibiotics, Cold medicine"
night_medication = "Antibiotics"
patient_name = "王小明"

daily_intake = False

def speak(text):
    os.system(f"say {text}")

try:
    alerted_morning = False
    alerted_afternoon = False
    alerted_evening = False
    alerted_night = False

    
    while True: 
        current_time = datetime.now().strftime('%H:%M') 
        
        if current_time > evening_time or daily_intake == True:
            print(f"當前時間：{current_time}")
            print(f"{patient_name}今天已經不用吃藥了")
            speak(f"當前時間：{current_time}")
            speak(f"{patient_name}今天已經不用吃藥了")
            break
    
        if current_time == morning_time and not alerted_morning:
            print(f"{current_time},該吃早上的藥了！")
            print(f"要吃的藥品名稱： {morning_medication}")
            speak(f"{current_time},該吃早上的藥了！")
            speak(f"要吃的藥品名稱： {morning_medication}")
            arduino.write(b'1') 
            alerted_morning = True
        elif current_time == afternoon_time and not alerted_afternoon:
            print(f"{current_time},該吃中午的藥了！")
            print(f"要吃的藥品名稱： {afternoon_medication}")
            speak(f"{current_time},該吃中午的藥了！")
            speak(f"要吃的藥品名稱： {afternoon_medication}")
            arduino.write(b'1') 
            alerted_afternoon = True
        elif current_time == evening_time and not alerted_evening:
            print(f"{current_time},該吃下午的藥了！")
            print(f"要吃的藥品名稱： {evening_medication}")
            speak(f"{current_time},該吃下午的藥了！")
            speak(f"要吃的藥品名稱： {evening_medication}")
            arduino.write(b'1') 
            alerted_evening = True
        elif current_time == night_time and not alerted_night:
            print(f"{current_time},該吃晚上的藥了！")
            print(f"要吃的藥品名稱： {'night_medication'}")
            speak(f"{current_time},該吃晚上的藥了！")
            speak(f"要吃的藥品名稱： {'night_medication'}")
            arduino.write(b'1') #轉動馬達給藥
            alerted_night = True
        else:
            time.sleep(20) #20sec檢查一次
            print({current_time},"還不用吃藥")
            
except KeyboardInterrupt:        
    pass



