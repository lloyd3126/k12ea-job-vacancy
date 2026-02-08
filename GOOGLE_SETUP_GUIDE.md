# Google Apps Script 設定指南

## 步驟 1: 建立 Google Sheets

1. 前往 [Google Sheets](https://sheets.google.com)
2. 建立一個新的試算表
3. 將試算表命名為 "K12EA職缺資料" 或任何你喜歡的名稱
4. 從瀏覽器網址列複製 Sheets ID
   - 網址格式：`https://docs.google.com/spreadsheets/d/YOUR_SHEET_ID/edit`
   - 複製 `YOUR_SHEET_ID` 部分

## 步驟 2: 建立 Google Apps Script

1. 前往 [Google Apps Script](https://script.google.com)
2. 點擊「新增專案」
3. 刪除預設的 `myFunction` 函數
4. 將 `google-apps-script.js` 檔案中的內容完整複製貼上
5. **重要**：修改第 11 行的 `SHEET_ID`：
   ```javascript
   const SHEET_ID = '你的Google_Sheets_ID';
   ```
   ⚠️ **必須替換為實際的 Sheets ID，不能留著預設值**

6. **測試設定**：
   - 點擊編輯器上方的函數選擇器
   - 選擇 `checkConfig` 函數
   - 點擊「執行」按鈕
   - 檢查執行記錄是否顯示「✅ 設定檢查通過」

7. **測試資料更新**：
   - 選擇 `testUpdate` 函數
   - 點擊「執行」按鈕
   - 檢查你的 Google Sheets 是否出現測試資料

## 步驟 3: 部署 Web 應用程式

1. 在 Apps Script 編輯器中，點擊右上角的「部署」→「新增部署」
2. 選擇類型：「Web 應用程式」
3. 設定：
   - **執行身分**：選擇「我」
   - **具有應用程式存取權限**：選擇「任何人」
4. 點擊「部署」
5. 複製生成的「Web 應用程式 URL」

## 步驟 4: 設定 Python 程式

1. 在 `main.py` 中找到這幾行：
   ```python
   # gas_url = "YOUR_GOOGLE_APPS_SCRIPT_URL_HERE"
   # send_to_google_sheet(flattened_data, gas_url)
   ```

2. 取消註解並替換URL：
   ```python
   gas_url = "你的Google_Apps_Script_Web應用程式URL"
   send_to_google_sheet(flattened_data, gas_url)
   ```

## 步驟 5: 測試

1. 執行 Python 程式：
   ```bash
   uv run main.py
   ```

2. 檢查 Google Sheets 是否有資料更新

## 注意事項

- **第一次執行**時，Google Apps Script 會要求授權存取 Google Sheets
- **資料會完全覆蓋**原有的工作表內容
- **自動格式化**包括：標題行加粗、藍色背景、自動調整欄寬
- **錯誤處理**：如果發送失敗，仍會保存本地 CSV 檔案

## 疑難排解

### ❌ TypeError: Cannot read properties of null (reading 'clear')

這個錯誤表示無法找到指定的 Google Sheets，通常是因為：

**解決步驟：**
1. **檢查 SHEET_ID 設定**：
   - 確認已將 `const SHEET_ID = 'YOUR_GOOGLE_SHEETS_ID_HERE';` 中的 `YOUR_GOOGLE_SHEETS_ID_HERE` 替換為實際的 Sheets ID
   - Sheets ID 格式應該類似：`1BxiMVs0XRA5nFMdKvBdBZjgmUUqptlbs74OgvE2upms`

2. **取得正確的 Sheets ID**：
   - 開啟你的 Google Sheets
   - 從網址複製 ID：`https://docs.google.com/spreadsheets/d/[這裡是SHEET_ID]/edit`

3. **測試設定**：
   ```javascript
   // 在 Apps Script 中執行這個函數
   function checkConfig()
   ```

4. **檢查權限**：
   - 確認 Google Apps Script 有存取該 Sheets 的權限
   - 試算表不能是私人且拒絕存取的狀態

### 權限問題
如果遇到權限錯誤，確認：
1. Google Apps Script 部署設定正確
2. 已授權腳本存取 Google Sheets
3. Sheets ID 正確無誤

### 資料格式問題
確認 Python 程式發送的資料格式正確：
- 必須是包含字典的陣列
- 每個字典的鍵值對應 CSV 欄位

### 網路連線問題
如果請求失敗：
1. 檢查網路連線
2. 確認 Google Apps Script URL 正確
3. 檢查防火牆設定

### 除錯技巧

1. **查看執行記錄**：
   - 在 Apps Script 編輯器中點擊「執行」→「查看執行記錄」
   - 檢查詳細的錯誤訊息和 console.log 輸出

2. **逐步測試**：
   - 先執行 `checkConfig()` 確認設定
   - 再執行 `testUpdate()` 測試資料更新
   - 最後測試 Python 程式的 POST 請求
