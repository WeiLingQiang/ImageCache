from __future__ import annotations

from pathlib import Path
from typing import Optional

import typer

from pdf_converter import pdf_to_text, pdf_to_html, pdf_to_docx, pdf_to_images


app = typer.Typer(help="将 PDF 转换成文本、HTML、DOCX 或图片的命令行工具")


@app.command()
def text(
    input_pdf: Path = typer.Argument(..., help="输入的 PDF 文件路径"),
    output: Optional[Path] = typer.Option(None, "-o", "--output", help="输出的 .txt 文件路径；不指定则打印到控制台"),
):
    if output is None:
        content = pdf_to_text(input_pdf)
        typer.echo(content)
    else:
        result = pdf_to_text(input_pdf, output)
        typer.echo(f"已导出: {result}")


@app.command()
def html(
    input_pdf: Path = typer.Argument(..., help="输入的 PDF 文件路径"),
    output: Path = typer.Option(..., "-o", "--output", help="输出的 .html 文件路径"),
):
    result = pdf_to_html(input_pdf, output)
    typer.echo(f"已导出: {result}")


@app.command()
def docx(
    input_pdf: Path = typer.Argument(..., help="输入的 PDF 文件路径"),
    output: Path = typer.Option(..., "-o", "--output", help="输出的 .docx 文件路径"),
):
    result = pdf_to_docx(input_pdf, output)
    typer.echo(f"已导出: {result}")


@app.command()
def images(
    input_pdf: Path = typer.Argument(..., help="输入的 PDF 文件路径"),
    output_dir: Path = typer.Option(..., "-o", "--output-dir", help="输出图片的文件夹"),
    dpi: int = typer.Option(144, help="渲染分辨率 (DPI)"),
    image_format: str = typer.Option("png", help="图片格式: png/jpg"),
    filename_pattern: str = typer.Option("page_{:03d}", help="文件名格式，包含一个页码占位符，例如 page_{:03d}"),
):
    paths = pdf_to_images(input_pdf, output_dir, dpi=dpi, image_format=image_format, filename_pattern=filename_pattern)
    for p in paths:
        typer.echo(p)


if __name__ == "__main__":
    app()

