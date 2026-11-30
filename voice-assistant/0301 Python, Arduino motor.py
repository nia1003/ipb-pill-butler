#!/usr/bin/env python
# coding: utf-8

# In[ ]:


import os
import speech_recognition as sr
import requests
import pyttsx3
import sqlite3
from datetime import datetime, timedelta
import time
import json
import serial
import csv

# 原程式A的import部分
from langchain.agents import AgentType, Tool, initialize_agent
from langchain.chains import LLMMathChain
from langchain.chat_models import ChatOpenAI
from langchain.utilities import SerpAPIWrapper, SQLDatabase
from langchain_experimental.sql import SQLDatabaseChain
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.tools.render import format_tool_to_openai_function
from langchain.agents.format_scratchpad import format_to_openai_function_messages
from langchain.agents.output_parsers import OpenAIFunctionsAgentOutputParser
from langchain.agents import AgentExecutor
from langchain.embeddings.openai import OpenAIEmbeddings
from langchain.vectorstores import Chroma
from langchain.text_splitter import CharacterTextSplitter
from langchain.document_loaders import DirectoryLoader
from langchain.chains import RetrievalQA
from langchain.agents.format_scratchpad import format_log_to_messages
from langchain.agents.output_parsers import JSONAgentOutputParser
from langchain import hub
from langchain.tools.render import render_text_description
from langchain.memory import ConversationBufferMemory

# 設定語音辨識
recognizer = sr.Recognizer()

# 設定文字轉語音
tts_engine = pyttsx3.init()

# 環境變量和API金鑰
os.environ.setdefault("OPENAI_API_KEY", "")  # set in your shell
os.environ.setdefault("SERPAPI_API_KEY", "")  # set in your shell
openai_api_key=os.environ["OPENAI_API_KEY"]

# 楊晴和譽瑄的檔案路徑，其中一個改註解
#path = 'C:/Users/sunny/Desktop/coding101/'
path = '/Users/claire/Desktop/coding 101/'

# 初始化和配置代碼
llm = ChatOpenAI(temperature=0, model="gpt-4")
search = SerpAPIWrapper()
llm_math_chain = LLMMathChain.from_llm(llm=llm, verbose=True)
loader = DirectoryLoader(path, glob='*.txt')
documents = loader.load()
# 初始化加載器
text_splitter = CharacterTextSplitter(chunk_size=100, chunk_overlap=0)
# 切割加載的 document
split_docs = text_splitter.split_documents(documents)
# 初始化 openai 的 embeddings 對象
embeddings = OpenAIEmbeddings()
# 將 document 通過 openai 的 embeddings 對象計算 embedding 向量訊息並臨時存入 Chroma 向量資料庫，用於後續查詢
docsearch = Chroma.from_documents(split_docs, embeddings)
# 創建問答對象
qa = RetrievalQA.from_chain_type(llm=llm, chain_type="stuff", retriever=docsearch.as_retriever(search_kwargs={"k": 1}))

def get_current_time(_):
    return datetime.now().strftime("%Y-%m-%d %H:%M")

def send_to_openai_api(text):
    """
    Sends text to OpenAI API and returns the response.
    """
    response = requests.post(
        "https://api.openai.com/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {openai_api_key}",
            "Content-Type": "application/json"
        },
        json={
            "model": "gpt-4",  # 指定模型
            "messages": [
                {"role": "system", "content": "You are a helpful assistant."},
                {"role": "user", "content": text}
            ],
            "max_tokens": 150
        }
    )

    # 檢查響應狀態碼
    if response.status_code == 200:
        response_data = response.json()

        if 'choices' in response_data and len(response_data['choices']) > 0:
            gpt_response = response_data['choices'][0]['message']['content']
            return gpt_response
    else:
        return "Error: Unable to get response from OpenAI API."
    
def process_with_ai(text):
    openai_api_key=os.environ["OPENAI_API_KEY"]

    data = {
        "model": "gpt-4",  
        "messages": [
            {"role": "system", "content": "將以下文本翻譯成繁體中文，並使其更加通順和自然:"},
            {"role": "user", "content": text}
        ]
    }

    try:
        response = requests.post(
            "https://api.openai.com/v1/chat/completions",
            headers={"Authorization": f"Bearer {openai_api_key}"},
            json=data
        )

        if response.status_code == 200:
            response_data = response.json()
            if 'choices' in response_data and len(response_data['choices']) > 0:
                # 提取並返回assistant的回答
                return response_data['choices'][0]['message']['content']
            else:
                return "AI處理成功，但未返回有效內容。"
        else:
            return f"AI處理出錯，狀態碼：{response.status_code}，錯誤信息：{response.text}"

    except requests.exceptions.RequestException as e:
        return f"發送請求到AI服務時出錯：{e}"

    except Exception as e:
        return f"AI處理時出現未知錯誤：{e}"



tools = [
    Tool(
        name="Search",
        func=search.run,
        description="只用來回答和即時情況有關的問題",
    ),
    Tool(
        name="Calculator",
        func=llm_math_chain.run,
        description="計算數字",
    ),
    Tool(
        name="medecine",
        func=qa.run,
        description="吃藥問題",
    ),
    Tool(
        name="現在時間",
        func=get_current_time,
        description="回答現在的時間",
    ),
    Tool(
        name="OpenAI API Sender",
        func=send_to_openai_api,
        description="回答chatgpt知道的內容，但不包括個人用藥."
    ),
    Tool(
    name="PersonalPreferences",
    func=qa.run,
    description="處理使用者個人偏好的問題",
    )

]
prompt = hub.pull("hwchase17/react-chat-json")
prompt = prompt.partial(
    tools=render_text_description(tools),
    tool_names=", ".join([t.name for t in tools]),
)

llm_with_tools = llm.bind(functions=[format_tool_to_openai_function(t) for t in tools])
llm_with_stop = llm.bind(stop=["\nObservation"])

# We need some extra steering, or the chat model forgets how to respond sometimes
TEMPLATE_TOOL_RESPONSE = """TOOL RESPONSE: 
---------------------
{observation}

USER'S INPUT
--------------------

Okay, so what is the response to my last comment? If using information obtained from the tools you must mention it explicitly without mentioning the tool names - I have forgotten all TOOL RESPONSES! Remember to respond with a markdown code snippet of a json blob with a single action, and NOTHING else - even if you just want to respond to the user. Do NOT respond with anything except a JSON snippet no matter what!"""

agent = (
    {
        "input": lambda x: x["input"],
        "agent_scratchpad": lambda x: format_log_to_messages(
            x["intermediate_steps"], template_tool_response=TEMPLATE_TOOL_RESPONSE
        ),
        "chat_history": lambda x: x["chat_history"],
    }
    | prompt
    | llm_with_tools
    | llm_with_stop
    | JSONAgentOutputParser()
)

memory = ConversationBufferMemory(memory_key="chat_history", return_messages=True)

# 定義Arduino參數以便向 Arduino 發送指令
COM_PORT = '/dev/cu.usbmodem14101'    # 指定通訊埠名稱
BAUD_RATES = 9600    # 設定傳輸速率
ser = serial.Serial(COM_PORT, BAUD_RATES)   # 初始化序列通訊埠
arduino = serial.Serial('/dev/cu.usbmodem14101', 9600)
time.sleep(2) # 等待 Arduino 初始化

def run_chat():
    agent_chain = initialize_agent(
        tools,
        llm,
        agent=AgentType.CHAT_CONVERSATIONAL_REACT_DESCRIPTION,
        verbose=True,
        memory=memory,
    )

    while True:
        try:
            with sr.Microphone() as mic:
                print("Listening...")
                audio = recognizer.listen(mic)

            try:
                text = recognizer.recognize_google(audio, language="zh-TW")
                print("You said:", text)
                    
            #加入if-else 一顆馬達如果接收到「我要吃藥」就轉動特定角度給藥
            # Send commands to Arduino based on voice input
                if "我要吃藥" in text:
                    arduino.write(b'1')  # Send '1' to Arduino to activate motor 1
                else:
                    # 傳送'2'到Arduino使另一顆馬達轉動讓他搖頭表示有在聆聽
                    arduino.write(b'2')  
                    
                    # 處理聊天邏輯
                    response = agent_chain.run(text)
                        
                    # 檢查是否是時間相關的問題
                    if "時間" in text or "幾點" in text:
                        ai_processed_response = process_with_ai(response)
                        response = ai_processed_response
                    print(response)
                    tts_engine.say(response)
                    tts_engine.runAndWait()
                        
            except sr.UnknownValueError:
                print("無法識別語音")
            except sr.RequestError as e:
                print(f"語音識別請求出錯：{e}")
            except Exception as e:
                print(f"處理語音時發生錯誤：{e}")
        except KeyboardInterrupt:
            print("程序被使用者中止")
            break
        except Exception as e:
            print(f"運行中發生意外錯誤：{e}")

run_chat()

''' 以下為0301後待測試部分 '''
# 讀取患者用藥時間
def get_medication_schedule(path):
    with open(path + "單一病患用藥資料.csv", newline='') as csvfile:
        reader = csv.reader(csvfile)
        next(reader) # 跳過第一列資料
        second_row = next(reader) # 取得第二列資料
        
        # 讀取時間
        morning_time = datetime.strptime(second_row[1][:-3], "%H:%M")
        afternoon_time = datetime.strptime(second_row[3][:-3], "%H:%M")
        evening_time = datetime.strptime(second_row[5][:-3], "%H:%M")
        night_time = datetime.strptime(second_row[7][:-3], "%H:%M")
        
        # 讀取用藥資料
        morning_medication = second_row[2]
        afternoon_medication = second_row[4]
        evening_medication = second_row[6]
        night_medication = second_row[8]
        return morning_time, afternoon_time, evening_time, night_time, morning_medication, afternoon_medication, evening_medication, night_medication

def speak(text):
    os.system(f"say {text}")
    

# 用API傳送用藥資料給web app
def send_info_to_web(weight, path):
    # current_time = datetime.now().strftime("%H:%M") # 真正的現在時間
    current_time = "08:05" # 模擬現在時間->超過早上用藥五分鐘
    current_time = datetime.strptime(current_time, "%H:%M")
    morning_time, afternoon_time, evening_time, night_time, morning_medication, afternoon_medication, evening_medication, night_medication = get_medication_schedule(path)

    # 確認現在時刻與用藥時刻關係
    if current_time < afternoon_time:
        medication_time = morning_time
    elif current_time < evening_time:
        medication_time = afternoon_time
    elif current_time < night_time:
        medication_time = evening_time
    else:
        medication_time = night_time

    # 傳送是否實際用藥
    data = {}
    if weight == "eaten":
        data = {
            "origin_time" : medication_time,
            "time": current_time,
            "medication_info": True
        }
    elif current_time == medication_time + timedelta(minutes=5):
        data = {
            "origin_time" : medication_time,
            "time": current_time,
            "medication_info": False
            }
    try:
        response = requests.post("http://localhost:4000/medtime", json=data)
        response.raise_for_status()
        print("資料傳送成功")
    except requests.exceptions.RequestException as err:
        print(f"資料傳送失敗，錯誤訊息: {err}")

        
#首先，從Arduino得到「重量」和「實際吃藥時間」並存成csv檔案
with open('weight_data.csv', mode='w', newline='') as file:
    writer = csv.writer(file)  # 創建 CSV 寫入器
    writer.writerow(['Weight', 'Timestamp'])  # 寫入 CSV 文件的標題行
    
    try:
        while True:
            arduino_data = arduino.readline().decode().strip()  # 讀取串口數據
            weight = 0
            if arduino_data:  # 確保讀取到了數據
                weight, _ = arduino_data.split(",")  # 分離重量數據和時間數據
                timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')  # 獲取當前時間
                writer.writerow([weight, timestamp])  # 將重量和時間寫入 CSV 文件
                print("重量:", weight)
                print("時間:", timestamp)
                
            send_info_to_web(weight, path)
            
    except serial.SerialException:
            print(f"無法連接到Arduino（端口：{arduino_port}）。請檢查連接。")
        

#時間到提醒吃藥，轉動馬達
try:
    morning_time, afternoon_time, evening_time, night_time, morning_medication, afternoon_medication, evening_medication, night_medication = get_medication_schedule(path)
    alerted_morning = False
    alerted_afternoon = False
    alerted_evening = False
    alerted_night = False
    daily_intake = False
    
    if weight == "eaten":
        daily_intake = True
    
    while True: 
        current_time = datetime.datetime.now().strftime('%H:%M')
        
        if current_time > night_time and daily_intake == True:
            speak(f"當前時間：{current_time}")
            speak(f"{patient_name}今天已經不用吃藥了")
            break
    
        if current_time == morning_time and not alerted_morning:
            speak(f"{current_time},該吃早上的藥了！")
            speak(f"要吃的藥品名稱： {morning_medication}")
            arduino.write(b'1') #轉動馬達給藥
            alerted_morning = True
        elif current_time == afternoon_time and not alerted_afternoon:
            speak(f"{current_time},該吃中午的藥了！")
            speak(f"要吃的藥品名稱： {'afternoon_medication'}")
            arduino.write(b'1') #轉動馬達給藥
            alerted_afternoon = True
        elif current_time == evening_time and not alerted_evening:
            speak(f"{current_time},該吃下午的藥了！")
            speak(f"要吃的藥品名稱： {'evening_medication'}")
            arduino.write(b'1') #轉動馬達給藥
            alerted_evening = True  
        elif current_time == night_time and not alerted_night:
            speak(f"{current_time},該吃晚上的藥了！")
            speak(f"要吃的藥品名稱： {'night_medication'}")
            arduino.write(b'1') #轉動馬達給藥
            alerted_night = True            
        else:
            time.sleep(60) #60sec檢查一次
            
except KeyboardInterrupt:        
    pass

