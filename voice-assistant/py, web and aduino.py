#完整展示: 接開發板，收到 Eaten/not eaten

from datetime import datetime, timedelta
import time
import requests
import cv2
import serial 

COM_PORT = '/dev/cu.usbmodem14101'    # 指定通訊埠名稱
BAUD_RATES = 9600    # 設定傳輸速率
ser = serial.Serial(COM_PORT, BAUD_RATES)   # 初始化序列通訊埠
arduino = serial.Serial('/dev/cu.usbmodem14101', 9600)
img_counter=0

# 用API傳送用藥資料給web app
# 設定用藥時刻


daily_intake = False

current_time = datetime.now()
morning_time = datetime.combine(datetime.now().date(), time(8, 0))
afternoon_time = datetime.combine(datetime.now().date(), time(13, 0))
evening_time = datetime.combine(datetime.now().date(), time(18, 0))
night_time = datetime.combine(datetime.now().date(), time(23, 0))

if current_time < afternoon_time:
    medication_time = morning_time
elif current_time < evening_time:
    medication_time = afternoon_time
elif current_time < night_time:
    medication_time = evening_time
else:
    medication_time = night_time

def send_info_to_web(weight):
    global daily_intake 
    # 傳送是否實際用藥
    data = {}
    if weight == "eaten":
        daily_intake = True
        data = {
            "origin_time" : medication_time.strftime("%Y-%m-%d %H:%M:%S"),
            "time": current_time.strftime("%Y-%m-%d %H:%M:%S"),
            "medication_info": True
        }
    elif weight == "not eaten":
        data = {
            "origin_time" : medication_time.strftime("%Y-%m-%d %H:%M:%S"),
            "time": current_time.strftime("%Y-%m-%d %H:%M:%S"),
            "medication_info": False
        }
    try:
        response = requests.post("http://localhost:4000/medtime", json=data)
        response.raise_for_status()
        print("資料傳送成功")
    except requests.exceptions.RequestException as err:
        print(f"資料傳送失敗，錯誤訊息: {err}")
try:
    while True:
        while ser.in_waiting:          # 若收到序列資料…
            data_raw = ser.readline()  # 讀取一行
            data = data_raw.decode()   # 用預設的UTF-8解碼
            if  data[0] == 'e':
                #print("j")
                send_info_to_web("eaten") #傳送資料給web
                time.sleep(60)  # 每60秒檢查一次
            elif current_time == medication_time + timedelta(minutes=5):
                send_info_to_web("not eaten")
                
            cam=cv2.VideoCapture(0) #拍照
            ret,frame=cam.read()
            img_name = "opencv_frame_{}.png".format(3)
            cv2.imwrite(img_name, frame)
            img_counter=img_counter+1
            

            print('接收到的原始資料：', data_raw)
            print('接收到的資料：', data)
            
except KeyboardInterrupt:
    ser.close()    # 清除序列通訊物件
    arduino.close()
    
