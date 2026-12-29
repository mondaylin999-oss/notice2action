from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "sample_documents"
OUT.mkdir(parents=True, exist_ok=True)

SAMPLES = {
    "scholarship_announcement.pdf": """
National Merit Scholarship Announcement
Organization: Yangon University Scholarship Office
Announcement date: 10 January 2027
Application opening date: 15 January 2027
Application deadline: 15 March 2027

Purpose: Support undergraduate students who demonstrate academic merit and financial need.

Target audience: Undergraduate students currently enrolled in Myanmar universities.

Eligibility requirements:
- Must be an undergraduate student.
- Must be a citizen of Myanmar.
- Minimum GPA of 3.0.
- Second-year and third-year students may apply.

Required documents:
- Academic transcript
- Recommendation letter
- National identification card
- Proof of enrollment

Application fee: MMK 5000
Location: Yangon University Scholarship Office
Contact: scholarships@example.edu
Application link: https://example.edu/scholarships/apply

Important conditions:
Applications received after 15 March 2027 will not be reviewed.
Incomplete applications will be rejected.
""",
    "internship_announcement.pdf": """
Software Engineering Internship Announcement
Organization: Ayeyar Digital Labs
Announcement date: 5 February 2027
Application deadline: 28 February 2027
Event date: 10 March 2027

Purpose: Recruit internship candidates for a 12-week software engineering program.

Target audience: Third-year and final-year undergraduate students in computer science or related fields.

Eligibility requirements:
- Must be a third-year or final-year undergraduate student.
- Field of study should be computer science, software engineering, or information technology.
- Applicants must be available from June 2027 to August 2027.

Required documents:
- Curriculum vitae
- Academic transcript
- Cover letter

Fees: Not specified
Location: Yangon, hybrid
Contact: careers@example.org
Application link: https://example.org/internships

Interview date: 20 March 2027
Important conditions: Shortlisted candidates will be contacted by email.
""",
    "university_examination_notice.pdf": """
University Examination Notice
Organization: Mandalay University Examination Department
Announcement date: 12 January 2027
Registration deadline: 30 January 2027
Examination date: 18 February 2027

Purpose: Inform students of the semester examination schedule and registration rules.

Target audience: All registered undergraduate students.

Required documents:
- Student identification card
- Examination admission slip

Fees: MMK 2000 examination registration fee
Location: Main campus examination halls
Contact: exams@example.edu

Important conditions:
Students must register before 30 January 2027.
Late registration is not permitted.
Bring the admission slip and student identification card to every examination.
""",
}


def write_pdf(filename: str, text: str) -> None:
    document = pymupdf.open()
    page = document.new_page()
    page.insert_textbox(pymupdf.Rect(54, 54, 540, 780), text.strip(), fontsize=11, fontname="helv")
    document.save(OUT / filename)
    document.close()


if __name__ == "__main__":
    for name, content in SAMPLES.items():
        write_pdf(name, content)
    print(f"Wrote {len(SAMPLES)} sample PDFs to {OUT}")
