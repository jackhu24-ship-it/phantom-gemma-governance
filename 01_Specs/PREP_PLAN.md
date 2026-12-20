# 202612 Build with Gemma: 305 CodeFest（Kaggle Session B 虛擬場）

> 建檔：2026-12-19（小米）｜狀態：`PREP`（準備中，未送件）

## 一、賽事資訊

| 項目 | 內容 |
| :--- | :--- |
| 主辦 | Google DeepMind／GDG on Campus FIU（305 CodeFest） |
| 場次 | **Session B：虛擬、非同步（2026-12-01 ~ 12-31）** |
| 送件截止 | **2026-12-31 23:45 ET**（台北時間約 2027-01-01 12:45） |
| 平台 | **Devpost opt-in ＋ Kaggle 送件（同一份作品）** |
| 模型 | Gemma 4 |
| 獎項 | Session B 虛擬場一名 Build with Gemma 優勝者（獎品依官方公告） |

## 二、必要動作清單

- [ ] 統帥登入 Devpost，opt in「Build with Gemma」挑戰
- [ ] 統帥登入 Kaggle，加入 `build-with-gemma-305-code-fest-dec-2026`（Accept rules）
- [ ] 作品完成後：Kaggle Writeup（必須正式 Submit，草稿不算）
- [ ] Devpost 同步送出同一份作品

## 三、分工（依統帥指示）

| 角色 | 負責 |
| :--- | :--- |
| **小米（我）** | 填資料、寫 Writeup 草稿、整理證據、跑測試、打包 |
| **統帥** | 登入、按下送件、處理小細節（規則確認、帳號、獎項資格） |

## 四、提案方向（草案，待統帥定奪）

1. **Gemma 4 驅動的 PHANToM 治理 agent demo**
   - 用 Gemma 4 當推理核心，包上我們的 ZDR 收執＋50 GB 熔斷＋1.35x 阻尼
   - 展示：給一句話任務 → 四圖一表 → 沙盒執行 → ZDR 0.00 MB 收執
2. **Gemma 4 本地裁判（critic）**
   - 33%/66% critic 接 Gemma 4，審核 agent 輸出
3. **Gemma 4 ✕ JEPA 世界模型預測器**

> 建議：方向 1 最能展現 PHANToM Grid 獨特性，且可用現成模組組裝。

## 五、資源

- Kaggle 免費 GPU：30 小時/週（統帥帳號已授權）
- 本機：Ollama 可拉 Gemma 4 做離線測試（前提下載量允許）

## 六、待統帥提供

- [ ] Devpost 登入（我無法代登入）
- [ ] 確認參賽身分類別（個人／團隊）
- [ ] 提案方向拍板

## 七、進度記錄

| 日期 | 事件 |
| :--- | :--- |
| 2026-12-19 | 賽事盤點發現本場次；建立本資料夾與準備計畫 |
