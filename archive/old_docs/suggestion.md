  2. Web 上傳未做安全檔名與路徑清理
      - 問題：web_app.py 直接使用 file.filename 拼接，存在路徑穿越風險。
      - 方案：使用 werkzeug.utils.secure_filename，並將上傳統一儲存到 per-task 子資料夾；嚴格限制副檔名與 MIME。
      - 影響：API 回傳結構應該不暴露實際檔案絕對路徑。
  4. 運行時自動安裝依賴
      - 問題：core/ocr_engine.py 在缺少 google-genai 時直接 pip install。這在封裝 app、企業環境與離線環境會直接失效。
      - 方案：移除運行時安裝，改為「啟動前檢查 + 明確提示」；必要時把 Gemini 放到 extras 依賴。
      - 影響：錯誤訊息與設定 UI 需更新。

  ## High（高風險/高成本後患）

  1. 專案資產污染（版本庫/發佈混在一起）
      - 問題：venv/, dist/, build/, test_output/, uploads/, __pycache__/, .pytest_cache, .DS_Store 全部在專案內。
      - 方案：新增 .gitignore，將所有產物剔除版本庫；把 demo/測試 PDF 移到 tests/fixtures/ 或獨立資料倉庫。
      - 影響：需要清理追蹤檔並重新定義資料交付方式。
  2. 流水線強制重置狀態（增量/回跑設計破壞）
      - 問題：core/pipeline.py 中 run_full_pipeline 強制把所有文檔設為 PENDING；任何增量流程會被打掉。
      - 方案：改為「按需重跑」：
          - 若 images/ocr/index 缺失才重置；
          - 或新增「重新處理」選項由 UI 控制。
      - 影響：狀態機與 UI 交互要調整。
  3. Web 任務狀態非持久化、無回收
      - 問題：web_app.py 內存 tasks 無持久化、無過期清理；重啟即丟失。
      - 方案：簡化為任務狀態寫入 SQLite 或 JSON 檔並加 TTL 清理；或明確標示為 demo。
      - 影響：API 返回需要對應變更。
  ## Medium（品質/可維護性/可測性）

  1. 依賴不可重現
      - 問題：requirements*.txt 全為範圍版本，無 lockfile。
      - 方案：引入 pip-tools 或 uv 生成 requirements.lock；或改為 pyproject.toml + extras。
  2. Web 安全細節不足
      - 問題：無檔案內容檢測、無上傳清理策略、回傳包含文件絕對路徑。
      - 方案：加入 MIME/魔數校驗、上傳後 hash 命名、任務完成後可選自動清理。
  3. 測試覆蓋偏薄
      - 問題：測試集中於索引/標準化，缺少：
          - ProcessingPipeline 全流程測試
          - OCR 模式切換與錯誤處理
          - Web 端 API (upload/start/status)
      - 方案：引入 integration tests + 小型 PDF fixtures + mock OCR。
  4. 版本更新檢查未配置
      - 問題：core/update_checker.py 內 GITHUB_OWNER/REPO 仍是 TODO。
      - 方案：固定倉庫名或改為配置項，並加入 API rate limit / cache。

      - 方案：建立集中 config.py 並標示來源優先級（CLI > env > UI）。

### 🔴 3. 增强错误处理和日志                                                                                                                            │
 │                                                                                                                                                         │
 │ **问题：**                                                                                                                                              │
 │ - `core/matcher.py:570` - 异常捕获后静默跳过（`pass`）                                                                                                  │
 │ - 用户无法了解处理失败的原因                                                                                                                            │
 │ - 缺少关键性能指标的日志                                                                                                                                │
 │                                                                                                                                                         │
 │ **解决方案：**                                                                                                                                          │
 │ 1. 替换所有 `pass` 为具体的错误日志                                                                                                                     │
 │ 2. 添加性能监控日志：                                                                                                                                   │
 │    - 每个 OCR 页面的处理时间                                                                                                                            │
 │    - 每个匹配窗口的耗时                                                                                                                                 │
 │    - 内存使用峰值                                                                                                                                       │
 │ 3. 在 UI 中展示错误摘要                                                                                                                                 │
 │                                                                                                                                                         │
 │ **实施步骤：**                                                                                                                                          │
 │ - 修改 `core/matcher.py:570`:                                                                                                                           │
 │   ```python                                                                                                                                             │
 │   except Exception as e:                                                                                                                                │
 │       logger.error(f"窗口处理失败: {e}", exc_info=True)                                                                                                 │
 │       # 记录失败的窗口信息以供调试                                                                                                                      │
 │   ```                                                                                                                                                   │
 │ - 在 `core/pipeline.py` 中添加性能日志                                                                                                                  │
 │ - 在 UI 中添加错误摘要对话框                                                                                                                            │
 │                                                                                                                                                         │
 │ **关键文件：**                                                                                                                                          │
 │ - `core/matcher.py:570`                                                                                                                                 │
 │ - `core/pipeline.py`                                                                                                                                    │
 │ - `ui/main_window_simple.py`

### 🔴 9. 优化内存管理                                                                                                                                  │
 │                                                                                                                                                         │
 │ **问题：**                                                                                                                                              │
 │ - 处理大型文档时内存占用过高                                                                                                                            │
 │ - `core/memory_utils.py` 存在但未充分利用                                                                                                               │
 │                                                                                                                                                         │
 │ **解决方案：**                                                                                                                                          │
 │ 1. 流式处理 PDF：                                                                                                                                       │
 │    - 不一次性加载所有页面                                                                                                                               │
 │    - 使用生成器逐页处理                                                                                                                                 │
 │ 2. 索引分片：                                                                                                                                           │
 │    - 当文档数超过 10,000 页时，将索引分为多个分片                                                                                                       │
 │    - 查询时并行搜索所有分片                                                                                                                             │
 │ 3. OCR 结果缓存优化：                                                                                                                                   │
 │    - 使用 LRU 缓存限制内存占用                                                                                                                          │
 │    - 自动清理旧缓存                                                                                                                                     │
 │                                                                                                                                                         │
 │ **实施步骤：**                                                                                                                                          │
 │ - 修改 `core/pipeline.py` 为流式处理                                                                                                                    │
 │ - 在 `core/matcher.py` 中实现索引分片                                                                                                                   │
 │ - 在 `core/ocr_engine.py` 中添加 LRU 缓存                                                                                                               │
 │                                                                                                                                                         │
 │ **预期效果：**                                                                                                                                          │
 │ - 内存占用减少 50%                                                                                                                                      │
 │ - 支持处理 10 倍以上的文档                                                                                                                              │
 │                                                                                                                                                         │
 │ **关键文件：**                                                                                                                                          │
 │ - `core/pipeline.py:100-300` - 流式处理                                                                                                                 │
 │ - `core/matcher.py:225-267` - 索引分片                                                                                                                  │
 │ - `core/ocr_engine.py` - LRU 缓存                                                                                                                       │
 │