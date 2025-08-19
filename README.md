# PDF Converter

一个将 PDF 转换为多种格式（文本、HTML、DOCX、图片）的 CLI 与 Web API 应用。

## 使用

安装依赖：

```bash
pip install -r requirements.txt
```

CLI：

```bash
python cli.py text input.pdf -o out.txt
python cli.py html input.pdf -o out.html
python cli.py docx input.pdf -o out.docx
python cli.py images input.pdf -o out_images --dpi 144 --image-format png
```

启动 API：

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

调用接口：

- POST `/convert?target_format=txt|html|docx|images`
  - `form-data` 文件字段名：`file`
  - 导出图片时可选参数：`dpi`、`image_format`

健康检查：`GET /healthz`
