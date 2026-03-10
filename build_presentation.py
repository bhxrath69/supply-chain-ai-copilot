from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_AUTO_SHAPE_TYPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt


OUTPUT_DIR = Path(__file__).parent / "presentations"
OUTPUT_PATH = OUTPUT_DIR / "Supply_Chain_AI_Copilot_Local_Edition.pptx"

BG = RGBColor(245, 242, 233)
INK = RGBColor(29, 37, 45)
ACCENT = RGBColor(17, 87, 64)
ACCENT_2 = RGBColor(190, 110, 64)
MUTED = RGBColor(88, 98, 108)
PANEL = RGBColor(255, 252, 245)


def set_slide_background(slide) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = BG


def add_title(slide, title: str, subtitle: str | None = None) -> None:
    box = slide.shapes.add_textbox(Inches(0.7), Inches(0.45), Inches(8.7), Inches(0.8))
    tf = box.text_frame
    p = tf.paragraphs[0]
    run = p.add_run()
    run.text = title
    run.font.name = "Aptos Display"
    run.font.bold = True
    run.font.size = Pt(24)
    run.font.color.rgb = INK
    if subtitle:
        p2 = tf.add_paragraph()
        p2.text = subtitle
        p2.font.name = "Aptos"
        p2.font.size = Pt(11)
        p2.font.color.rgb = MUTED


def add_footer(slide, text: str) -> None:
    box = slide.shapes.add_textbox(Inches(0.7), Inches(7.0), Inches(8.5), Inches(0.3))
    p = box.text_frame.paragraphs[0]
    p.text = text
    p.font.name = "Aptos"
    p.font.size = Pt(9)
    p.font.color.rgb = MUTED


def add_bullets(slide, items: list[str], left: float = 0.9, top: float = 1.55, width: float = 8.1, height: float = 5.0) -> None:
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = box.text_frame
    tf.word_wrap = True
    for index, item in enumerate(items):
        p = tf.paragraphs[0] if index == 0 else tf.add_paragraph()
        p.text = item
        p.level = 0
        p.font.name = "Aptos"
        p.font.size = Pt(19)
        p.font.color.rgb = INK
        p.space_after = Pt(8)


def add_panel(slide, left: float, top: float, width: float, height: float, title: str, body: list[str], accent: RGBColor) -> None:
    shape = slide.shapes.add_shape(
        MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE,
        Inches(left),
        Inches(top),
        Inches(width),
        Inches(height),
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = PANEL
    shape.line.color.rgb = accent
    shape.line.width = Pt(1.5)

    header = slide.shapes.add_textbox(Inches(left + 0.18), Inches(top + 0.14), Inches(width - 0.36), Inches(0.35))
    p = header.text_frame.paragraphs[0]
    p.text = title
    p.font.name = "Aptos Display"
    p.font.bold = True
    p.font.size = Pt(15)
    p.font.color.rgb = accent

    body_box = slide.shapes.add_textbox(Inches(left + 0.18), Inches(top + 0.56), Inches(width - 0.36), Inches(height - 0.7))
    tf = body_box.text_frame
    tf.word_wrap = True
    for index, item in enumerate(body):
        para = tf.paragraphs[0] if index == 0 else tf.add_paragraph()
        para.text = item
        para.font.name = "Aptos"
        para.font.size = Pt(13)
        para.font.color.rgb = INK
        para.space_after = Pt(5)


def add_banner(slide, text: str) -> None:
    shape = slide.shapes.add_shape(
        MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE,
        Inches(0.75),
        Inches(5.95),
        Inches(8.0),
        Inches(0.6),
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = ACCENT
    shape.line.color.rgb = ACCENT
    box = slide.shapes.add_textbox(Inches(0.95), Inches(6.08), Inches(7.6), Inches(0.28))
    p = box.text_frame.paragraphs[0]
    p.text = text
    p.font.name = "Aptos"
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = RGBColor(255, 255, 255)
    p.alignment = PP_ALIGN.CENTER


def build_deck() -> Path:
    OUTPUT_DIR.mkdir(exist_ok=True)
    prs = Presentation()
    prs.slide_width = Inches(10)
    prs.slide_height = Inches(7.5)

    slides = [
        (
            "Supply Chain AI Copilot",
            "Local Edition | Project overview, engineering timeline, and stabilization work",
            [
                "Fully local analytics assistant for shipment-order CSV data",
                "Stack: Streamlit, pandas, Plotly, Ollama, phi3:mini",
                "Design pattern: LLM generates Python, pandas computes answer",
                "Current state: app working, local model integrated, safety pipeline hardened",
            ],
        ),
        (
            "Problem This Project Solves",
            None,
            [
                "Business users need fast answers from operational data without writing pandas manually",
                "Cloud AI can be costly, slow, or incompatible with local data privacy requirements",
                "This app keeps both inference and analytics local on a laptop",
                "Users ask plain-English questions; the system returns data-backed answers and charts",
            ],
        ),
        (
            "Architecture",
            None,
            [
                "User question enters Streamlit chat UI",
                "Schema metadata from df is assembled into a compact prompt",
                "Ollama runs phi3:mini locally and returns Python",
                "Cleaner sanitizes output before AST validation",
                "Restricted executor runs the code against df",
                "Result is rendered as scalar, table, or chart",
            ],
        ),
        (
            "Project Timeline",
            "Reconstructed from current code and March 10, 2026 repair session",
            [
                "Phase 1: Base local-first app built with Streamlit, pandas, Plotly, Ollama, phi3:mini",
                "Phase 2: Environment brought up; Python deps installed; Ollama runtime installed separately",
                "Phase 3: phi3:mini pulled successfully and Streamlit app launched",
                "Phase 4: First failures observed: invalid Python, callable root errors, weak model outputs",
                "Phase 5: Stabilization pass added cleaning, stricter prompt, safe exec, and fallback behavior",
                "Phase 6: Quality-control pass blocked trivial outputs like result = df",
            ],
        ),
        (
            "Root Cause Analysis",
            None,
            [
                "The main failure was not Streamlit or Ollama infrastructure",
                "Small local models like phi3:mini often return prose, markdown, empty text, None, or weak code",
                "The original validator expected executable Python immediately",
                "Malformed or unusual call shapes triggered errors such as Unsupported callable root: None",
                "Result: good local architecture, but brittle LLM-to-Python handoff",
            ],
        ),
        (
            "Production Repair Work",
            None,
            [
                "Added strict prompt rules and concrete examples in utils/prompt.py",
                "Added utils/code_cleaner.py to strip markdown fences and wrapper text",
                "Improved AST root extraction for chained pandas calls",
                "Added utils/safe_exec.py to isolate restricted execution",
                "Blocked empty output, literal None, and trivial result = df responses",
                "Added fallback summary output so demos do not break on bad model generations",
            ],
        ),
        (
            "Current File Map",
            None,
            [
                "app.py: Streamlit UI, chat flow, rendering, fallback messaging",
                "data_processor.py: CSV load, date parsing, derived metrics, schema prompt",
                "local_ai_agent.py: Ollama call, cleaning, validation, execution orchestration",
                "visualization.py: deterministic charts and result formatting",
                "utils/prompt.py, code_cleaner.py, safe_exec.py: hardening utilities",
                "PROJECT_DOCUMENTATION.md: detailed technical and project narrative",
            ],
        ),
        (
            "Safety And Reliability",
            None,
            [
                "LLM output is never executed raw",
                "Code is sanitized, then parsed with AST before exec",
                "Forbidden patterns include import, exec, eval, subprocess, os., sys., open(",
                "Only pd and df are exposed to the execution environment",
                "Assignment to result is mandatory",
                "If execution fails, fallback analytics preserve demo continuity",
            ],
        ),
        (
            "Known Limits",
            None,
            [
                "phi3:mini remains a lightweight model, so query quality is not perfect",
                "Fallback output keeps the UI alive but can hide that a query was not truly answered",
                "Validator is intentionally restrictive and may block some legitimate pandas patterns",
                "Streamlit still emits deprecation warnings for use_container_width",
                "This is a hardened app-layer safety model, not a formal secure sandbox",
            ],
        ),
        (
            "Next Improvements",
            None,
            [
                "Replace use_container_width with width='stretch'",
                "Add unit tests for cleaner, validator, and execution fallbacks",
                "Expose model selection and health checks in the sidebar",
                "Add structured logging and query traces",
                "Add query templates or few-shot routing for better phi3 reliability",
                "Consider stronger local models when hardware allows",
            ],
        ),
    ]

    for index, (title, subtitle, bullets) in enumerate(slides):
        slide = prs.slides.add_slide(prs.slide_layouts[6])
        set_slide_background(slide)
        add_title(slide, title, subtitle)

        if index == 0:
            add_panel(slide, 0.75, 1.75, 3.9, 3.65, "Core Mission", [
                "Answer supply-chain questions locally",
                "Protect data by keeping inference on-device",
                "Translate natural language into pandas safely",
            ], ACCENT)
            add_panel(slide, 5.0, 1.75, 4.0, 3.65, "Current Status", [
                "UI running",
                "Ollama connected",
                "phi3:mini active",
                "Validation path hardened",
            ], ACCENT_2)
            add_banner(slide, "LLM generates code. pandas produces the actual business answer.")
        elif index == 2:
            add_panel(slide, 0.8, 1.8, 8.5, 3.2, "Flow", bullets, ACCENT)
            add_banner(slide, "Local question -> cleaned Python -> validated execution -> visible result")
        elif index == 5:
            add_panel(slide, 0.8, 1.65, 4.1, 4.65, "Code Hardening", bullets[:3], ACCENT)
            add_panel(slide, 5.1, 1.65, 4.1, 4.65, "Runtime Hardening", bullets[3:], ACCENT_2)
        elif index == 7:
            add_panel(slide, 0.8, 1.7, 8.4, 4.5, "Guardrails", bullets, ACCENT)
        else:
            add_bullets(slide, bullets)

        add_footer(slide, f"Supply Chain AI Copilot | Slide {index + 1}")

    prs.save(OUTPUT_PATH)
    return OUTPUT_PATH


if __name__ == "__main__":
    path = build_deck()
    print(path)
