from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from typing import Iterable

from pypdf import PdfReader, PdfWriter
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas


ROOT = Path(__file__).resolve().parents[2]
DIST = ROOT / "dist"
OUTPUT = DIST / "Algorithms_and_Optimization_for_Learning_Course_Notes.pdf"
COVER = DIST / "_cover_and_contents.pdf"
MANIFEST = DIST / "MANIFEST.txt"


@dataclass(frozen=True)
class Material:
    title: str
    path: str


MATERIALS: tuple[Material, ...] = (
    Material("Week 1 — Optimization Fundamentals", "week1_full_materials/optimization_week1.pdf"),
    Material("Week 2 — Convex Optimization", "week2_full_materials/lecture2.pdf"),
    Material("Week 3 — GPU Algorithms", "week3_full_materials/lecture3_new.pdf"),
    Material("Week 4 — Algorithmic Paradigms", "week4_full_materials/lecture4.pdf"),
    Material("Week 5 — Deep-Learning Optimization I", "week5_full_materials/lecture5.pdf"),
    Material("Week 6 — Deep-Learning Optimization II", "week6_full_materials/lecture6.pdf"),
    Material("Week 7 — Scaling and Parameterization", "week7_full_materials/lecture7.pdf"),
    Material("Week 7 Supplement — muP Official Demo", "week7_full_materials/1_mup_official_demo.pdf"),
    Material("Week 7 Supplement — muP Feature Learning", "week7_full_materials/2_mup_feature_learning.pdf"),
    Material("Week 8 — Distributed Training", "week8_full_materials/lecture8.pdf"),
    Material("Week 9 — Loss Landscapes and Hessians", "week9_full_materials/lecture9.pdf"),
    Material("Week 10 Supplement — LoRA Adaptation", "week10_full_materials/adaptation_lora_lecture_notes.pdf"),
    Material("Week 10 Supplement — Steepest Descent on Manifolds", "week10_full_materials/流形上的最速下降_讲义.pdf"),
    Material("Week 10 Supplement — A Scientific Theory of Deep Learning?", "week10_full_materials/深度学习会有理论吗？.pdf"),
    Material("Week 11 — Optimistic Sampling", "week11_full_materials/Optimistic_sampling.pdf"),
    Material("Week 11 — Temporal Optimization", "week11_full_materials/temporal_optimization.pdf"),
    Material("Week 12 — Reinforcement-Learning Optimization", "week12_full_materials/lecture12.pdf"),
    Material("Week 12 Supplement — Probabilistic View of UCB and KG", "week12_full_materials/乐观ucb和KG的概率理解.pdf"),
    Material("Week 13 — Deep Reinforcement Learning", "week13_full_materials/deepRL_new.pdf"),
    Material("Week 13 Supplement — Options", "week13_full_materials/option.pdf"),
    Material("Week 13 Supplement — Stable-Baselines3 Reading", "week13_full_materials/sb3_reading.pdf"),
    Material("Week 14 — PPO with Friends", "week14_full_materials/PPOwithFriends.pdf"),
    Material("Week 14 Supplement — From TRPO to PPO, DPO, and GRPO", "week14_full_materials/从TRPO到PPO_DPO_GRPO.pdf"),
)


def require_sources(materials: Iterable[Material]) -> None:
    missing = [m.path for m in materials if not (ROOT / m.path).is_file()]
    if missing:
        raise FileNotFoundError("Missing source PDFs:\n" + "\n".join(missing))


def page_count(path: Path) -> int:
    return len(PdfReader(str(path), strict=False).pages)


def draw_wrapped(c: canvas.Canvas, text: str, x: float, y: float, width: float, font: str, size: float, leading: float) -> float:
    words = text.split()
    line = ""
    for word in words:
        candidate = word if not line else f"{line} {word}"
        if c.stringWidth(candidate, font, size) <= width:
            line = candidate
        else:
            c.drawString(x, y, line)
            y -= leading
            line = word
    if line:
        c.drawString(x, y, line)
        y -= leading
    return y


def build_cover(counts: list[int]) -> int:
    DIST.mkdir(parents=True, exist_ok=True)
    c = canvas.Canvas(str(COVER), pagesize=A4)
    width, height = A4

    c.setTitle("Algorithms and Optimization for Learning — Course Lecture Notes")
    c.setAuthor("Course materials assembled from ConanXu-math/algorithm_and_optimization_for_learning")

    c.setFont("Helvetica-Bold", 27)
    c.drawCentredString(width / 2, height - 155, "Algorithms and Optimization")
    c.drawCentredString(width / 2, height - 193, "for Learning")
    c.setFont("Helvetica", 15)
    c.drawCentredString(width / 2, height - 242, "Combined Course Lecture Notes")
    c.setFont("Helvetica", 11)
    c.drawCentredString(width / 2, height - 282, "Tongji University / Shanghai Institute for Intelligent Education")
    c.drawCentredString(width / 2, height - 302, "Weeks 1–14")
    c.setFont("Helvetica-Oblique", 9)
    c.drawCentredString(width / 2, 88, "Source repository: ConanXu-math/algorithm_and_optimization_for_learning")
    c.drawCentredString(width / 2, 72, "Exercises, solutions, external research papers, code, and datasets are excluded.")
    c.showPage()

    c.setFont("Helvetica-Bold", 20)
    c.drawString(54, height - 66, "Contents")
    c.setFont("Helvetica", 8.5)
    y = height - 100
    first_source_page = 3
    running_page = first_source_page
    for index, (material, count) in enumerate(zip(MATERIALS, counts), start=1):
        prefix = f"{index:02d}. {material.title}"
        page_text = str(running_page)
        max_title_width = width - 54 - 54 - 42
        while c.stringWidth(prefix, "Helvetica", 8.5) > max_title_width and len(prefix) > 8:
            prefix = prefix[:-2] + "…"
        c.drawString(54, y, prefix)
        c.drawRightString(width - 54, y, page_text)
        y -= 26
        running_page += count
    c.setFont("Helvetica-Oblique", 8)
    c.drawString(54, 48, "Page numbers refer to this combined PDF.")
    c.save()
    return len(PdfReader(str(COVER), strict=False).pages)


def merge_sources(cover_pages: int, counts: list[int]) -> None:
    writer = PdfWriter()
    writer.append(str(COVER), import_outline=False)

    for material in MATERIALS:
        source = ROOT / material.path
        reader = PdfReader(str(source), strict=False)
        writer.append(reader, outline_item=material.title, import_outline=False)

    writer.add_metadata(
        {
            "/Title": "Algorithms and Optimization for Learning — Combined Course Lecture Notes",
            "/Author": "Course materials from ConanXu-math/algorithm_and_optimization_for_learning",
            "/Subject": "Algorithms, optimization, deep learning, and reinforcement learning",
            "/Keywords": "optimization, algorithms, deep learning, reinforcement learning, Tongji University",
        }
    )
    with OUTPUT.open("wb") as fh:
        writer.write(fh)

    expected = cover_pages + sum(counts)
    actual = page_count(OUTPUT)
    if actual != expected:
        raise RuntimeError(f"Page-count mismatch: expected {expected}, got {actual}")


def write_manifest(cover_pages: int, counts: list[int]) -> None:
    lines = [
        "Algorithms and Optimization for Learning — Combined Course Lecture Notes",
        "",
        f"Cover/contents pages: {cover_pages}",
        f"Source PDF count: {len(MATERIALS)}",
        f"Total pages: {page_count(OUTPUT)}",
        "",
        "Included sources:",
    ]
    page = cover_pages + 1
    for index, (material, count) in enumerate(zip(MATERIALS, counts), start=1):
        lines.append(f"{index:02d}. page {page:>4} | {count:>3} pages | {material.title} | {material.path}")
        page += count
    digest = sha256(OUTPUT.read_bytes()).hexdigest()
    lines.extend(["", f"SHA-256: {digest}", ""])
    MANIFEST.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    require_sources(MATERIALS)
    counts = [page_count(ROOT / m.path) for m in MATERIALS]
    cover_pages = build_cover(counts)
    merge_sources(cover_pages, counts)
    write_manifest(cover_pages, counts)
    print(MANIFEST.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
