from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.enums import TA_LEFT, TA_CENTER

from config import COLORS, DONE_STATUSES, PRIORITY_COLORS
from utils import extract_description_text, get_epic_name, is_done, calculate_analytics


def register_fonts():
    try:
        pdfmetrics.registerFont(TTFont('DejaVuSans', 'DejaVuSans.ttf'))
        pdfmetrics.registerFont(TTFont('DejaVuSans-Bold', 'DejaVuSans-Bold.ttf'))
        return 'DejaVuSans', 'DejaVuSans-Bold'
    except:
        try:
            import os
            if os.name == 'nt':
                arial_path = 'C:\\Windows\\Fonts\\arial.ttf'
                arial_bold_path = 'C:\\Windows\\Fonts\\arialbd.ttf'
                pdfmetrics.registerFont(TTFont('Arial', arial_path))
                pdfmetrics.registerFont(TTFont('Arial-Bold', arial_bold_path))
                return 'Arial', 'Arial-Bold'
            else:
                pdfmetrics.registerFont(TTFont('Liberation', 'LiberationSans-Regular.ttf'))
                pdfmetrics.registerFont(TTFont('Liberation-Bold', 'LiberationSans-Bold.ttf'))
                return 'Liberation', 'Liberation-Bold'
        except:
            print("⚠️ Не вдалося завантажити Unicode шрифт")
            return 'Helvetica', 'Helvetica-Bold'


def get_priority_color(priority):
    color_key = PRIORITY_COLORS.get(priority, 'background')
    return colors.HexColor(COLORS[color_key])


def get_status_color(status):
    if is_done(status):
        return colors.HexColor(COLORS['good_accent'])
    return colors.HexColor(COLORS['background'])


def create_analytics_table(analytics, font_name, font_bold):
    data = []
    
    header_style = ParagraphStyle(
        'AnalyticsHeader',
        fontName=font_bold,
        fontSize=10,
        textColor=colors.HexColor(COLORS['header_text']),
        alignment=TA_LEFT
    )
    
    cell_style = ParagraphStyle(
        'AnalyticsCell',
        fontName=font_name,
        fontSize=10,
        textColor=colors.HexColor(COLORS['text']),
        alignment=TA_LEFT
    )
    
    data.append([
        Paragraph('<b>Метрика</b>', header_style),
        Paragraph('<b>Значення</b>', header_style)
    ])
    
    data.append([
        Paragraph('Всього задач', cell_style),
        Paragraph(str(analytics['total']), cell_style)
    ])
    
    data.append([
        Paragraph('Виконано', cell_style),
        Paragraph(f"{analytics['done']} ({analytics['completion_rate']:.1f}%)", cell_style)
    ])
    
    data.append([
        Paragraph('В роботі', cell_style),
        Paragraph(str(analytics['in_progress']), cell_style)
    ])
    
    data.append([
        Paragraph('До виконання', cell_style),
        Paragraph(str(analytics['todo']), cell_style)
    ])
    
    table = Table(data, colWidths=[6*inch, 4.86*inch])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor(COLORS['header_bg'])),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor(COLORS['borders'])),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
    ]))
    
    return table


def create_assignee_table(analytics, font_name, font_bold):
    if not analytics['by_assignee']:
        return None
    
    data = []
    
    header_style = ParagraphStyle(
        'AssigneeHeader',
        fontName=font_bold,
        fontSize=10,
        textColor=colors.HexColor(COLORS['header_text']),
        alignment=TA_LEFT
    )
    
    cell_style = ParagraphStyle(
        'AssigneeCell',
        fontName=font_name,
        fontSize=10,
        textColor=colors.HexColor(COLORS['text']),
        alignment=TA_LEFT
    )
    
    data.append([
        Paragraph('<b>Виконавець</b>', header_style),
        Paragraph('<b>Задач</b>', header_style),
        Paragraph('<b>Виконано</b>', header_style),
        Paragraph('<b>% виконання</b>', header_style)
    ])
    
    sorted_assignees = sorted(
        analytics['by_assignee'].items(),
        key=lambda x: x[1]['total'],
        reverse=True
    )
    
    for assignee, stats in sorted_assignees:
        completion = (stats['done'] / stats['total'] * 100) if stats['total'] > 0 else 0
        data.append([
            Paragraph(assignee, cell_style),
            Paragraph(str(stats['total']), cell_style),
            Paragraph(str(stats['done']), cell_style),
            Paragraph(f"{completion:.0f}%", cell_style)
        ])
    
    table = Table(data, colWidths=[5*inch, 1.95*inch, 1.95*inch, 1.95*inch])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor(COLORS['header_bg'])),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor(COLORS['borders'])),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
    ]))
    
    return table


def create_issues_table(issues, font_name, font_bold):

    if not issues:
        return None
    
    header_style = ParagraphStyle(
        'HeaderStyle',
        fontName=font_bold,
        fontSize=10,
        textColor=colors.HexColor(COLORS['header_text']),
        leading=12,
        alignment=TA_LEFT
    )
    
    cell_style = ParagraphStyle(
        'CellStyle',
        fontName=font_name,
        fontSize=9,
        textColor=colors.HexColor(COLORS['text']),
        leading=11,
        alignment=TA_LEFT
    )
    
    code_style = ParagraphStyle(
        'CodeStyle',
        fontName=font_bold,
        fontSize=9,
        textColor=colors.HexColor(COLORS['text']),
        leading=11,
        alignment=TA_LEFT
    )
    
    data = [[
        Paragraph('Код', header_style),
        Paragraph('Назва', header_style),
        Paragraph('Епік', header_style),
        Paragraph('Статус', header_style),
        Paragraph('Опис', header_style),
        Paragraph('Виконавець', header_style),
        Paragraph('Пріоритет', header_style)
    ]]
    
    cell_backgrounds = []  
    
    for issue in issues:
        fields = issue.get('fields', {})
        
        epic = get_epic_name(fields)
        summary = fields.get('summary', '')
        if len(summary) > 60:
            summary = summary[:57] + '...'
        
        description = extract_description_text(fields.get('description'))
        if len(description) > 80:
            description = description[:77] + '...'
        
        assignee = fields.get('assignee', {}).get('displayName', 'Не призначено') if fields.get('assignee') else 'Не призначено'
        priority = fields.get('priority', {}).get('name', '') if fields.get('priority') else '-'
        status = fields.get('status', {}).get('name', '')
        
        epic_display = epic
        if len(epic) > 40:
            epic_display = epic[:37] + '...'
        
        row = [
            Paragraph(f'<b>{issue.get("key", "")}</b>', code_style),  
            Paragraph(summary, cell_style),
            Paragraph(epic_display, cell_style),
            Paragraph(status, cell_style),
            Paragraph(description, cell_style),
            Paragraph(assignee, cell_style),
            Paragraph(priority, cell_style)
        ]
        data.append(row)
        
        status_color = get_status_color(status)
        priority_color = get_priority_color(priority)
        cell_backgrounds.append({
            'status_col': 3,     
            'status_color': status_color,
            'priority_col': 6, 
            'priority_color': priority_color
        })
    
    table = Table(data, colWidths=[1*inch, 2.5*inch, 1.5*inch, 1.2*inch, 2.3*inch, 1.6*inch, 0.76*inch])
    
    style_commands = [
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor(COLORS['header_bg'])),
        ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor(COLORS['background'])), 
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor(COLORS['borders'])),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
    ]
    
    for i, bg_info in enumerate(cell_backgrounds, start=1):
       
        style_commands.append((
            'BACKGROUND',
            (bg_info['status_col'], i),
            (bg_info['status_col'], i),
            bg_info['status_color']
        ))

        style_commands.append((
            'BACKGROUND',
            (bg_info['priority_col'], i),
            (bg_info['priority_col'], i),
            bg_info['priority_color']
        ))
    
    table.setStyle(TableStyle(style_commands))
    
    return table


def create_summary_table(analytics, project_name, font_name, font_bold):
    cell_style = ParagraphStyle(
        'SummaryCell',
        fontName=font_name,
        fontSize=10,
        textColor=colors.HexColor(COLORS['text']),
        alignment=TA_LEFT
    )
    
    data = [[
        Paragraph(f'<b>{project_name}</b>', ParagraphStyle('SummaryBold', fontName=font_bold, fontSize=10)),
        Paragraph(f"Всього: {analytics['total']}", cell_style),
        Paragraph(f"В роботі: {analytics['in_progress']}", cell_style),
        Paragraph(f"До виконання: {analytics['todo']}", cell_style)
    ]]
    
    table = Table(data, colWidths=[3*inch, 2.62*inch, 2.62*inch, 2.62*inch])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor(COLORS['background'])),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor(COLORS['borders'])),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
    ]))
    
    return table


def export_to_pdf(all_project_data, filename="jira_export.pdf"):

    try:
        font_name, font_bold = register_fonts()
        
        doc = SimpleDocTemplate(
            filename,
            pagesize=landscape(A4),
            rightMargin=30,
            leftMargin=30,
            topMargin=30,
            bottomMargin=30
        )
        
        elements = []
        
        title_style = ParagraphStyle(
            'Title',
            fontName=font_bold,
            fontSize=18,
            textColor=colors.HexColor(COLORS['header_bg']),
            spaceAfter=20,
            alignment=TA_CENTER
        )
        
        section_style = ParagraphStyle(
            'Section',
            fontName=font_bold,
            fontSize=14,
            textColor=colors.HexColor(COLORS['header_bg']),
            spaceAfter=12,
            spaceBefore=12,
            alignment=TA_LEFT
        )
        
        subsection_style = ParagraphStyle(
            'Subsection',
            fontName=font_bold,
            fontSize=12,
            textColor=colors.HexColor(COLORS['text']),
            spaceAfter=10,
            alignment=TA_LEFT
        )
        
        title = Paragraph(
            f"Звіт по задачам Jira - {datetime.now().strftime('%d.%m.%Y')}",
            title_style
        )
        elements.append(title)
        elements.append(Spacer(1, 0.3*inch))
        
        if all_project_data.get('current_sprint'):
            elements.append(Paragraph("ПОТОЧНІ СПРИНТИ ТА АКТУАЛЬНІ ЗАДАЧІ", section_style))
            elements.append(Spacer(1, 0.2*inch))
            
            for project_key, project_data in all_project_data['current_sprint'].items():
                issues = project_data.get('issues', [])
                project_name = project_data.get('name', project_key)
                is_detailed = project_data.get('detailed', False)
                
                if not issues:
                    continue
                
                elements.append(Paragraph(f"Проект: {project_name} ({project_key})", subsection_style))
                
                analytics = calculate_analytics(issues)
                
                if is_detailed:
                    elements.append(create_analytics_table(analytics, font_name, font_bold))
                    elements.append(Spacer(1, 0.15*inch))
                    
                    assignee_table = create_assignee_table(analytics, font_name, font_bold)
                    if assignee_table:
                        elements.append(Paragraph("Розподіл по виконавцям:", subsection_style))
                        elements.append(assignee_table)
                        elements.append(Spacer(1, 0.15*inch))

                    elements.append(Paragraph("Задачі:", subsection_style))
                    issues_table = create_issues_table(issues, font_name, font_bold)
                    if issues_table:
                        elements.append(issues_table)
                    
                    elements.append(PageBreak())
                else:
                    summary_table = create_summary_table(analytics, project_name, font_name, font_bold)
                    elements.append(summary_table)
                    elements.append(Spacer(1, 0.1*inch))
        
        if all_project_data.get('incomplete'):
            has_incomplete = any(
                project_data.get('issues')
                for project_data in all_project_data['incomplete'].values()
            )
            
            if has_incomplete:
                elements.append(PageBreak())
                elements.append(Paragraph("НЕЗАВЕРШЕНІ ЗАДАЧІ (БЕЗ СПРИНТУ)", section_style))
                elements.append(Spacer(1, 0.2*inch))
                
                for project_key, project_data in all_project_data['incomplete'].items():
                    issues = project_data.get('issues', [])
                    project_name = project_data.get('name', project_key)
                    is_detailed = project_data.get('detailed', False)
                    
                    if not issues:
                        continue
                    
                    elements.append(Paragraph(f"Проект: {project_name} ({project_key})", subsection_style))
                    
                    analytics = calculate_analytics(issues)
                    
                    if is_detailed:

                        elements.append(create_analytics_table(analytics, font_name, font_bold))
                        elements.append(Spacer(1, 0.15*inch))
                        
                        assignee_table = create_assignee_table(analytics, font_name, font_bold)
                        if assignee_table:
                            elements.append(Paragraph("Розподіл по виконавцям:", subsection_style))
                            elements.append(assignee_table)
                            elements.append(Spacer(1, 0.15*inch))
                        
                        elements.append(Paragraph("Задачі:", subsection_style))
                        issues_table = create_issues_table(issues, font_name, font_bold)
                        if issues_table:
                            elements.append(issues_table)
                        
                        elements.append(PageBreak())
                    else:
                        summary_table = create_summary_table(analytics, project_name, font_name, font_bold)
                        elements.append(summary_table)
                        elements.append(Spacer(1, 0.1*inch))
        
        doc.build(elements)
        print(f"✓ PDF експортовано: {filename}")
        
    except Exception as e:
        print(f"Помилка експорту PDF: {e}")
        import traceback
        traceback.print_exc()

