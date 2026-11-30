#!/usr/bin/env python
# coding: utf-8

# In[ ]:


#聊天機器人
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


from langchain.agents import AgentType, Tool, initialize_agent
from langchain.chains import LLMMathChain

from langchain_community.chat_models import ChatOpenAI
from langchain_community.utilities import SQLDatabase, SerpAPIWrapper
from langchain_community.vectorstores import Chroma
from langchain_community.document_loaders import DirectoryLoader

#from langchain.utilities import SerpAPIWrapper
#from langchain.vectorstores import Chroma
#from langchain.document_loaders import DirectoryLoader
from langchain_experimental.sql import SQLDatabaseChain
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.tools.render import format_tool_to_openai_function
from langchain.agents.format_scratchpad import format_to_openai_function_messages
from langchain.agents.output_parsers import OpenAIFunctionsAgentOutputParser
from langchain.agents import AgentExecutor
from langchain.embeddings.openai import OpenAIEmbeddings
from langchain.text_splitter import CharacterTextSplitter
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
path = 'C:/Users/sunny/Desktop/coding101/'
#path = '/Users/claire/Desktop/coding 101/'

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
                    #arduino.write(b'1')  # Send '1' to Arduino to activate motor 1
                    continue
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

