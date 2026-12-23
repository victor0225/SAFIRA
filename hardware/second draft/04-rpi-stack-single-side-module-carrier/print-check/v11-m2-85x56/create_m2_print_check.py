"""Create a 1:1 A4 module-fit check document from KiCad SVG plots."""

from pathlib import Path

from PIL import Image, ImageChops
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Mm, Pt


HERE = Path(__file__).resolve().parent
TOP_CAPTURE_PNG = HERE / "v11-top-1to1.png"
BOTTOM_CAPTURE_PNG = HERE / "v11-bottom-mirrored-1to1.png"
TOP_PNG = HERE / "v11-top-1to1-cropped.png"
BOTTOM_PNG = HERE / "v11-bottom-mirrored-1to1-cropped.png"
OUTPUT = HERE / "SAFIRA_04_V11_85x56_M2_1to1_module_fit_check_A4.docx"
BOARD_WIDTH_MM = 85
BOARD_HEIGHT_MM = 56


def add_heading(document: Document, text: str) -> None:
  paragraph = document.add_paragraph()
  paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
  run = paragraph.add_run(text)
  run.bold = True
  run.font.size = Pt(10)


def crop_to_board(capture_path: Path, cropped_path: Path) -> None:
  image = Image.open(capture_path).convert("RGB")
  background = Image.new("RGB", image.size, "white")
  bounds = ImageChops.difference(image, background).getbbox()
  if bounds is None:
    raise RuntimeError(f"No board content found in {capture_path}")
  image.crop(bounds).save(cropped_path)


def add_board_image(document: Document, image_path: Path) -> None:
  paragraph = document.add_paragraph()
  paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
  paragraph.paragraph_format.space_after = Pt(2)
  paragraph.add_run().add_picture(
      str(image_path), width=Mm(BOARD_WIDTH_MM), height=Mm(BOARD_HEIGHT_MM))


def main() -> None:
  if not TOP_CAPTURE_PNG.exists() or not BOTTOM_CAPTURE_PNG.exists():
    raise FileNotFoundError("Create the top and bottom PNG files from the KiCad SVG plots first.")
  crop_to_board(TOP_CAPTURE_PNG, TOP_PNG)
  crop_to_board(BOTTOM_CAPTURE_PNG, BOTTOM_PNG)

  document = Document()
  section = document.sections[0]
  section.page_width = Mm(210)
  section.page_height = Mm(297)
  section.top_margin = Mm(8)
  section.bottom_margin = Mm(8)
  section.left_margin = Mm(8)
  section.right_margin = Mm(8)

  style = document.styles["Normal"]
  style.font.name = "Arial"
  style.font.size = Pt(8)
  style.paragraph_format.space_after = Pt(0)

  title = document.add_paragraph()
  title.alignment = WD_ALIGN_PARAGRAPH.CENTER
  title.paragraph_format.space_after = Pt(3)
  run = title.add_run("SAFIRA 04 v11 M2 - 1:1 Module Fit Check")
  run.bold = True
  run.font.size = Pt(13)

  note = document.add_paragraph()
  note.alignment = WD_ALIGN_PARAGRAPH.CENTER
  note.paragraph_format.space_after = Pt(3)
  note.add_run("Print at 100%. Board outline: 85 x 56 mm. Mounting holes: M2 clearance 2.2 mm.")

  add_heading(document, "FRONT: ESP32 + PCM5102A + PAM8403 module side")
  add_board_image(document, TOP_PNG)
  add_heading(document, "BACK: mirrored alignment check")
  add_board_image(document, BOTTOM_PNG)

  document.save(OUTPUT)
  print(OUTPUT)


if __name__ == "__main__":
  main()
