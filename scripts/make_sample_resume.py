"""Generate a real, valid sample resume PDF for end-to-end testing."""
import sys
from pathlib import Path


def escape(text: str) -> str:
    return text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def make_pdf(lines: list[str]) -> bytes:
    y = 780
    content = ["BT", "/F1 11 Tf", "50 TL"]
    for line in lines:
        content.append(f"1 0 0 1 56 {y} Tm ({escape(line)}) Tj")
        y -= 18
    content.append("ET")
    stream = "\n".join(content).encode("latin-1")

    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 5 0 R >> >> /Contents 4 0 R >>",
        f"<< /Length {len(stream)} >>\nstream\n".encode() + stream + b"\nendstream",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]
    out = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for idx, obj in enumerate(objects, start=1):
        offsets.append(len(out))
        out += f"{idx} 0 obj\n".encode() + obj + b"\nendobj\n"
    xref_pos = len(out)
    out += f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n".encode()
    for off in offsets[1:]:
        out += f"{off:010d} 00000 n \n".encode()
    out += f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode()
    return bytes(out)


if __name__ == "__main__":
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("sample_resume.pdf")
    lines = [
        "ANANYA SHARMA",
        "Email: ananya.sharma@example.com | Phone: +91-9876543210",
        "",
        "EDUCATION",
        "B.Tech Computer Science, Indian Institute of Technology Delhi, 2022-2026, CGPA 8.7",
        "",
        "SKILLS",
        "Python, Java, C++, JavaScript, TypeScript, React, Node.js, SQL, PostgreSQL,",
        "Data Structures, Algorithms, System Design, Docker, AWS, Git, Machine Learning",
        "",
        "PROJECTS",
        "PlacementTrack - Full-stack placement dashboard built with Next.js, FastAPI,",
        "PostgreSQL and ChromaDB. Implemented skill-gap analysis and 7-day planner.",
        "Distributed Cache Simulator - Implemented LRU and consistent hashing in Java.",
        "",
        "EXPERIENCE",
        "Software Engineering Intern, Atlassian, Summer 2025. Built REST APIs in Python",
        "and improved test coverage for the notification service by 32 percent.",
        "",
        "ACHIEVEMENTS",
        "Solved 340 LeetCode problems; Codeforces rating 1650; Dean's List 2024.",
    ]
    target.write_bytes(make_pdf(lines))
    print(f"Wrote {target} ({target.stat().st_size} bytes)")
