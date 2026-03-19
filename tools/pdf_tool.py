from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
import io

def generate_pdf(title: str, content: dict, pdf_type: str = "notes"):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []

    # Title style
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#6366F1'),
        spaceAfter=20
    )

    # Heading style
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=16,
        textColor=colors.HexColor('#1F2937'),
        spaceAfter=10
    )

    # Body style
    body_style = ParagraphStyle(
        'CustomBody',
        parent=styles['Normal'],
        fontSize=12,
        textColor=colors.HexColor('#374151'),
        spaceAfter=8,
        leading=18
    )

    # Add title
    story.append(Paragraph(title, title_style))
    story.append(Spacer(1, 0.2*inch))

    if pdf_type == "notes":
        # Notes PDF
        if "result" in content:
            story.append(Paragraph(str(content["result"]), body_style))

    elif pdf_type == "flashcards":
        # Flashcards PDF
        if "flashcards" in content:
            for i, card in enumerate(content["flashcards"]):
                story.append(Paragraph(f"Card {i+1}", heading_style))
                data = [
                    ["Front", card.get("front", "")],
                    ["Back", card.get("back", "")],
                    ["Difficulty", card.get("difficulty", "")],
                    ["Memory Tip", card.get("memory_tip", "")]
                ]
                table = Table(data, colWidths=[1.5*inch, 5*inch])
                table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#EEF2FF')),
                    ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#1F2937')),
                    ('FONTSIZE', (0, 0), (-1, -1), 11),
                    ('PADDING', (0, 0), (-1, -1), 8),
                    ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#E5E7EB')),
                    ('ROWBACKGROUNDS', (0, 0), (-1, -1), [colors.white, colors.HexColor('#F9FAFB')])
                ]))
                story.append(table)
                story.append(Spacer(1, 0.2*inch))

    elif pdf_type == "mcq":
        # MCQ PDF
        if "questions" in content:
            for i, q in enumerate(content["questions"]):
                story.append(Paragraph(f"Q{i+1}: {q.get('question', '')}", heading_style))
                for key, val in q.get("options", {}).items():
                    story.append(Paragraph(f"  {key}. {val}", body_style))
                story.append(Paragraph(f"Answer: {q.get('correct_answer', '')}", body_style))
                story.append(Spacer(1, 0.1*inch))

    elif pdf_type == "planner":
        # Study Planner PDF
        if "plan" in content:
            for day in content["plan"]:
                story.append(Paragraph(f"Day {day.get('day')} – {day.get('date', '')}", heading_style))
                topics = ", ".join(day.get("topics", []))
                tasks = ", ".join(day.get("tasks", []))
                story.append(Paragraph(f"Topics: {topics}", body_style))
                story.append(Paragraph(f"Tasks: {tasks}", body_style))
                story.append(Paragraph(f"Type: {day.get('type', '')}", body_style))
                story.append(Spacer(1, 0.1*inch))

    doc.build(story)
    buffer.seek(0)
    return buffer