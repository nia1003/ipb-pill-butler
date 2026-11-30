#!/usr/bin/env python
# coding: utf-8

# In[18]:


#測試serial模組 看Python和Arduino是否成功串連
#0301 目前可以傳送1給Arduino 讓馬達可以轉

import serial  # 引用pySerial模組

COM_PORT = '/dev/cu.usbmodem14101'    # 指定通訊埠名稱
BAUD_RATES = 9600    # 設定傳輸速率
ser = serial.Serial(COM_PORT, BAUD_RATES)   # 初始化序列通訊埠
arduino = serial.Serial('/dev/cu.usbmodem14101', 9600)

try:
    while True:
        while ser.in_waiting:          # 若收到序列資料…
            data_raw = ser.readline()  # 讀取一行
            data = data_raw.decode()   # 用預設的UTF-8解碼
            print('接收到的原始資料：', data_raw)
            print('接收到的資料：', data)
            arduino.write(b'1')
            
except KeyboardInterrupt:
    ser.close()    # 清除序列通訊物件
    


# In[3]:




