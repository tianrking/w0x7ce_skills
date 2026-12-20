# 可選：微信公眾號草稿箱 API（`scripts/push_wechat_draft.py`）

本腳本為**可選進階入口**，僅使用 Python 標準函式庫，**預設 `--dry-run` 不發起任何網路請求**。僅在使用者明確授權寫入目標公眾號草稿箱時使用；本腳本**只呼叫 `draft/add` 建立草稿，不呼叫群發／發布介面**。

## 前置條件

1. 已在微信公眾平台設定開發者 **IP 白名單**，並準備 `AppID` 與 `AppSecret`。
2. 透過環境變數注入憑證（嚴禁寫入 Git 或檔案）：

```bash
export WECHAT_APP_ID="your-app-id"
export WECHAT_APP_SECRET="your-app-secret"
```

## 常用命令

```bash
# 1. 離線預演（不連網，檢查標題、摘要、封面與正文圖片路徑）
python3 SKILL_DIR/scripts/push_wechat_draft.py \
  --source /path/to/article-source \
  --cover images/cover.png \
  --render-md --theme editorial

# 2. 明確授權後寫入草稿箱（回傳 media_id）
python3 SKILL_DIR/scripts/push_wechat_draft.py \
  --source /path/to/article-source \
  --cover images/cover.png \
  --author "作者名稱" \
  --render-md --theme editorial \
  --apply
```

可選參數：`--digest`（未指定時自動取正文前 110 字純文字）、`--source-url`（原文連結）、`--link-style visible|anchor`。

## 安全與驗證邊界

- 未進行真實公眾號帳號線上 API 實測；首次使用建議先在測試號或草稿箱重新開啟核對正文、封面與圖片是否正確顯示。
- 上傳封面使用 `material/add_material`（圖片永久素材），正文圖片使用 `media/uploadimg` 替換為微信 CDN URL。
