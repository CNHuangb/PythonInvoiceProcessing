# InvoiceFlow

中文 | [English](README.en.md)

小商家发票自动处理原型：上传 PDF / 扫描件 → OCR 提取 → 校验 → 查重 → 审核看板 → 导出 Excel/CSV。

## 技术栈

| 层 | 选型 |
|---|---|
| API | FastAPI + Uvicorn |
| ORM | SQLAlchemy |
| 数据库 | SQLite（可切 PostgreSQL） |
| OCR | Tesseract 5 + pytesseract |
| PDF 文本提取 | pdfplumber |
| 仪表盘 | Streamlit |
| 导出 | pandas + openpyxl |
| 测试 | pytest |

## 项目结构

```
PythonInvoiceProcessing/
├── app/
│   ├── api/            # FastAPI 路由（上传、列表、导出）
│   ├── core/           # config.py, database.py
│   ├── models/         # SQLAlchemy 模型
│   ├── schemas/        # Pydantic 模型
│   ├── services/       # ocr.py / extractor.py / validator.py / dedup.py / pipeline.py
│   └── dashboard/      # Streamlit 应用
├── samples/            # 样本发票 + ground_truth.json
├── scripts/            # 准确率评估脚本
├── tests/              # pytest 测试
├── uploads/            # 上传文件存储（不进 git）
├── requirements.txt
└── README.md
```

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 安装 Tesseract OCR 引擎（Windows）

```powershell
winget install --id UB-Mannheim.TesseractOCR -e --accept-package-agreements --accept-source-agreements
```

安装后默认路径 `C:\Program Files\Tesseract-OCR\tesseract.exe`，代码里已自动探测。

### 3. 启动 FastAPI 后端

```bash
python -m uvicorn app.main:app --reload --port 8000
```

Swagger 文档：http://127.0.0.1:8000/docs

### 4. 启动 Streamlit 仪表盘

```bash
python -m streamlit run app/dashboard/app.py --server.port 8501
```

看板地址：http://localhost:8501（侧边栏可切换 中文 / English）

## 支持的发票格式

- 英文格式发票（`Invoice No:`、`Invoice Date:`、`Grand Total:`）
- 中国增值税专用发票（`发票号码`、`开票日期`、`价税合计（小写）`）
- 扫描件 / 图片：走 Tesseract OCR
- 原生 PDF：走 pdfplumber 文本层

## 运行测试

```bash
python -m pytest tests/ -v
```

## 准确率评估

```bash
python scripts/evaluate_accuracy.py
```

输出字段级 accuracy / precision / recall。

## API 一览

| 方法 | 路径 | 说明 |
|---|---|---|
| POST | `/api/invoices/upload` | 上传发票文件 |
| GET | `/api/invoices` | 发票列表（可按 status 筛选） |
| GET | `/api/invoices/{id}` | 发票详情 |
| GET | `/api/export/csv` | 导出 CSV |
| GET | `/api/export/excel` | 导出 Excel |
| GET | `/health` | 健康检查 |

## 查重策略

1. **文件哈希查重**：SHA-256，防止同一文件重复上传
2. **语义查重**：`(供应商 + 发票号 + 总金额)` 三元组，防止同发票换文件重复报销

## 已知限制

- OCR 准确率受图片质量影响较大，建议 300 DPI 以上扫描件
- 字段抽取基于正则规则，对非标准格式发票可能漏识别
- 暂未支持多币种符号（€ £ ¥）的文本表达，目前只匹配货币符号本身