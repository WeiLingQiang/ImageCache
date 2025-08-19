from __future__ import annotations

import io
import tempfile
import zipfile
from pathlib import Path
from typing import List

from fastapi import FastAPI, File, UploadFile, HTTPException, Query
from fastapi.responses import PlainTextResponse, HTMLResponse, FileResponse, StreamingResponse, JSONResponse

from pdf_converter import pdf_to_text, pdf_to_html, pdf_to_docx, pdf_to_images


app = FastAPI(title="PDF Converter API", version="1.0.0")


@app.get("/healthz")
def healthz():
    return {"status": "ok"}


@app.post("/convert")
async def convert(
    file: UploadFile = File(..., description="上传 PDF 文件"),
    target_format: str = Query(..., description="目标格式: txt/html/docx/images"),
    dpi: int = Query(144, description="当导出图片时使用的 DPI"),
    image_format: str = Query("png", description="图片格式: png/jpg，仅当 target_format=images 时有效"),
):
    target_format = target_format.lower()
    if target_format not in {"txt", "html", "docx", "images"}:
        raise HTTPException(status_code=400, detail="target_format 必须是 txt/html/docx/images 之一")

    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="仅支持上传 PDF 文件")

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_pdf = Path(tmpdir) / file.filename
        content = await file.read()
        tmp_pdf.write_bytes(content)

        if target_format == "txt":
            text = pdf_to_text(tmp_pdf)
            return PlainTextResponse(text, media_type="text/plain; charset=utf-8")

        if target_format == "html":
            out_html = Path(tmpdir) / (Path(file.filename).stem + ".html")
            pdf_to_html(tmp_pdf, out_html)
            return FileResponse(out_html, media_type="text/html; charset=utf-8", filename=out_html.name)

        if target_format == "docx":
            out_docx = Path(tmpdir) / (Path(file.filename).stem + ".docx")
            pdf_to_docx(tmp_pdf, out_docx)
            return FileResponse(out_docx, media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document", filename=out_docx.name)

        if target_format == "images":
            out_dir = Path(tmpdir) / "images"
            images: List[Path] = pdf_to_images(tmp_pdf, out_dir, dpi=dpi, image_format=image_format)

            # Zip all images into one archive for download
            zip_bytes = io.BytesIO()
            with zipfile.ZipFile(zip_bytes, mode="w", compression=zipfile.ZIP_DEFLATED) as zf:
                for p in images:
                    zf.write(p, arcname=p.name)
            zip_bytes.seek(0)

            return StreamingResponse(zip_bytes, media_type="application/zip", headers={"Content-Disposition": f"attachment; filename={Path(file.filename).stem}_images.zip"})

    raise HTTPException(status_code=500, detail="未知错误")

