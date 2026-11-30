2024/3/4
1. 時間到提醒吃藥✅
2. 傳送患者規定用藥時間✅
3. 需實際三組串聯

2024/2/28
1. 傳輸馬達轉動指令至模型組✅
2. 接收模型組重量偵測資料✅
3. 傳送已吃藥訊息至web app組：使用api✅

2024/1/9 19:35 待優化
1. 把語音回覆變成全中文：目前發現使用4.0即可達成 ✅
2. 加強聊天記憶功能：楊晴 (先暫且保持現狀)
3. 回答個人化問題(Tools)：譽瑄 ✅ 
4. 加強AI聊天功能，而非一問一答 (未來目標)
5. 維護病患個人隱私問題 (未來目標)
此版本(agent.demo)是單純的聊天機器人，可直接在電腦上運行而尚未與Arduino進行連接，不需要連接開發板。

**功能詳述**
AI語音聊天機器人能夠接收用戶的語音指令，使用自然語言處理技術理解用戶目的，並透過OpenAI和SerpAPI讓機器人能夠流暢地用中文回答問題，包括簡單的數學計算、日常問答、用藥相關問題以及使用者個人化的回覆等。另外還具有聊天記憶的功能，可以記住聊天內容

**程式設計重點**
1. 主程式：循環聆聽並使用聊天機器人的邏輯處理進行回應
2. 導入函式庫和工具
   * speech_recognition：語音輸入轉換為文字。
   * pyttsx3：用於將文字回應轉換為語音。
   * requests：向 API 發送 HTTP 請求，包括 OpenAI API 和 SerpAPI。
   * sqlite3：用於操作 SQLite 數據庫。
   * datetime、time：用於處理日期和時間操作。
   * json：用於處理 JSON 數據。
   * langchain_experimental：用於自然語言處理、聊天機器人功能等。
3. 定義聊天機器人Tools：Search、Calculator、medecine、PersonalPreferences、現在時間和 OpenAI API Sender
4. 連結OpenAI：send_to_openai_api 和 process_with_ai 函數根據用戶輸入獲取OpenAI回應


