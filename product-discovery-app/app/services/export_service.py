import io
import json
from typing import Tuple, Dict, Any, List
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, ListFlowable, ListItem
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
import svgwrite


class ExportService:
    """Service for exporting documents and designs."""
    
    async def export_srs_pdf(self, srs) -> Tuple[bytes, str]:
        """Export SRS document as PDF."""
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter, topMargin=0.75*inch, bottomMargin=0.75*inch)
        
        styles = getSampleStyleSheet()
        styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            spaceAfter=30,
            textColor=colors.HexColor('#1f2937')
        ))
        styles.add(ParagraphStyle(
            name='SectionTitle',
            parent=styles['Heading2'],
            fontSize=16,
            spaceBefore=20,
            spaceAfter=10,
            textColor=colors.HexColor('#374151')
        ))
        styles.add(ParagraphStyle(
            name='SubSection',
            parent=styles['Heading3'],
            fontSize=12,
            spaceBefore=15,
            spaceAfter=8,
            textColor=colors.HexColor('#4b5563')
        ))
        
        story = []
        content = srs.content
        
        # Title
        story.append(Paragraph(srs.title, styles['CustomTitle']))
        story.append(Paragraph(f"Version: {srs.version}", styles['Normal']))
        story.append(Spacer(1, 20))
        
        # Introduction
        if 'introduction' in content:
            intro = content['introduction']
            story.append(Paragraph("1. Introduction", styles['SectionTitle']))
            
            if 'purpose' in intro:
                story.append(Paragraph("1.1 Purpose", styles['SubSection']))
                story.append(Paragraph(intro['purpose'], styles['Normal']))
            
            if 'scope' in intro:
                story.append(Paragraph("1.2 Scope", styles['SubSection']))
                story.append(Paragraph(intro['scope'], styles['Normal']))
            
            if 'overview' in intro:
                story.append(Paragraph("1.3 Overview", styles['SubSection']))
                story.append(Paragraph(intro['overview'], styles['Normal']))
        
        # Functional Requirements
        if 'functional_requirements' in content and content['functional_requirements']:
            story.append(Paragraph("2. Functional Requirements", styles['SectionTitle']))
            
            for req in content['functional_requirements']:
                req_id = req.get('id', 'FR-XXX')
                title = req.get('title', 'Requirement')
                desc = req.get('description', '')
                priority = req.get('priority', 'Medium')
                
                story.append(Paragraph(f"{req_id}: {title}", styles['SubSection']))
                story.append(Paragraph(f"Description: {desc}", styles['Normal']))
                story.append(Paragraph(f"Priority: {priority}", styles['Normal']))
                story.append(Spacer(1, 10))
        
        # Non-Functional Requirements
        if 'non_functional_requirements' in content and content['non_functional_requirements']:
            story.append(Paragraph("3. Non-Functional Requirements", styles['SectionTitle']))
            
            for req in content['non_functional_requirements']:
                req_id = req.get('id', 'NFR-XXX')
                title = req.get('title', 'Requirement')
                desc = req.get('description', '')
                category = req.get('category', 'General')
                
                story.append(Paragraph(f"{req_id}: {title} ({category})", styles['SubSection']))
                story.append(Paragraph(desc, styles['Normal']))
                story.append(Spacer(1, 10))
        
        # User Stories
        if 'user_stories' in content and content['user_stories']:
            story.append(Paragraph("4. User Stories", styles['SectionTitle']))
            
            for us in content['user_stories']:
                us_id = us.get('id', 'US-XXX')
                as_a = us.get('as_a', 'user')
                i_want = us.get('i_want', '')
                so_that = us.get('so_that', '')
                
                story.append(Paragraph(f"{us_id}", styles['SubSection']))
                story.append(Paragraph(f"As a {as_a}, I want {i_want}, so that {so_that}", styles['Normal']))
                
                if 'acceptance_criteria' in us and us['acceptance_criteria']:
                    story.append(Paragraph("Acceptance Criteria:", styles['Normal']))
                    for ac in us['acceptance_criteria']:
                        story.append(Paragraph(f"• {ac}", styles['Normal']))
                
                story.append(Spacer(1, 10))
        
        # Constraints
        if 'constraints' in content and content['constraints']:
            story.append(Paragraph("5. Constraints", styles['SectionTitle']))
            for constraint in content['constraints']:
                story.append(Paragraph(f"• {constraint}", styles['Normal']))
        
        # Assumptions
        if 'assumptions' in content and content['assumptions']:
            story.append(Paragraph("6. Assumptions", styles['SectionTitle']))
            for assumption in content['assumptions']:
                story.append(Paragraph(f"• {assumption}", styles['Normal']))
        
        doc.build(story)
        buffer.seek(0)
        return buffer.read(), "application/pdf"
    
    async def export_srs_docx(self, srs) -> Tuple[bytes, str]:
        """Export SRS document as Word document."""
        doc = Document()
        content = srs.content
        
        # Title
        title = doc.add_heading(srs.title, 0)
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        doc.add_paragraph(f"Version: {srs.version}")
        doc.add_paragraph("")
        
        # Introduction
        if 'introduction' in content:
            intro = content['introduction']
            doc.add_heading("1. Introduction", level=1)
            
            if 'purpose' in intro:
                doc.add_heading("1.1 Purpose", level=2)
                doc.add_paragraph(intro['purpose'])
            
            if 'scope' in intro:
                doc.add_heading("1.2 Scope", level=2)
                doc.add_paragraph(intro['scope'])
            
            if 'overview' in intro:
                doc.add_heading("1.3 Overview", level=2)
                doc.add_paragraph(intro['overview'])
        
        # Functional Requirements
        if 'functional_requirements' in content and content['functional_requirements']:
            doc.add_heading("2. Functional Requirements", level=1)
            
            for req in content['functional_requirements']:
                req_id = req.get('id', 'FR-XXX')
                title = req.get('title', 'Requirement')
                desc = req.get('description', '')
                priority = req.get('priority', 'Medium')
                
                doc.add_heading(f"{req_id}: {title}", level=2)
                doc.add_paragraph(f"Description: {desc}")
                doc.add_paragraph(f"Priority: {priority}")
        
        # Non-Functional Requirements
        if 'non_functional_requirements' in content and content['non_functional_requirements']:
            doc.add_heading("3. Non-Functional Requirements", level=1)
            
            for req in content['non_functional_requirements']:
                req_id = req.get('id', 'NFR-XXX')
                title = req.get('title', 'Requirement')
                desc = req.get('description', '')
                category = req.get('category', 'General')
                
                doc.add_heading(f"{req_id}: {title} ({category})", level=2)
                doc.add_paragraph(desc)
        
        # User Stories
        if 'user_stories' in content and content['user_stories']:
            doc.add_heading("4. User Stories", level=1)
            
            for us in content['user_stories']:
                us_id = us.get('id', 'US-XXX')
                as_a = us.get('as_a', 'user')
                i_want = us.get('i_want', '')
                so_that = us.get('so_that', '')
                
                doc.add_heading(us_id, level=2)
                doc.add_paragraph(f"As a {as_a}, I want {i_want}, so that {so_that}")
                
                if 'acceptance_criteria' in us and us['acceptance_criteria']:
                    doc.add_paragraph("Acceptance Criteria:")
                    for ac in us['acceptance_criteria']:
                        doc.add_paragraph(f"• {ac}", style='List Bullet')
        
        # Constraints
        if 'constraints' in content and content['constraints']:
            doc.add_heading("5. Constraints", level=1)
            for constraint in content['constraints']:
                doc.add_paragraph(f"• {constraint}", style='List Bullet')
        
        # Assumptions
        if 'assumptions' in content and content['assumptions']:
            doc.add_heading("6. Assumptions", level=1)
            for assumption in content['assumptions']:
                doc.add_paragraph(f"• {assumption}", style='List Bullet')
        
        buffer = io.BytesIO()
        doc.save(buffer)
        buffer.seek(0)
        return buffer.read(), "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    
    async def export_srs_markdown(self, srs) -> Tuple[bytes, str]:
        """Export SRS document as Markdown."""
        content = srs.content
        md = []
        
        md.append(f"# {srs.title}\n")
        md.append(f"**Version:** {srs.version}\n\n")
        
        # Introduction
        if 'introduction' in content:
            intro = content['introduction']
            md.append("## 1. Introduction\n")
            
            if 'purpose' in intro:
                md.append("### 1.1 Purpose\n")
                md.append(f"{intro['purpose']}\n\n")
            
            if 'scope' in intro:
                md.append("### 1.2 Scope\n")
                md.append(f"{intro['scope']}\n\n")
            
            if 'overview' in intro:
                md.append("### 1.3 Overview\n")
                md.append(f"{intro['overview']}\n\n")
        
        # Functional Requirements
        if 'functional_requirements' in content and content['functional_requirements']:
            md.append("## 2. Functional Requirements\n")
            
            for req in content['functional_requirements']:
                md.append(f"### {req.get('id', 'FR-XXX')}: {req.get('title', '')}\n")
                md.append(f"**Description:** {req.get('description', '')}\n\n")
                md.append(f"**Priority:** {req.get('priority', 'Medium')}\n\n")
        
        # Non-Functional Requirements
        if 'non_functional_requirements' in content and content['non_functional_requirements']:
            md.append("## 3. Non-Functional Requirements\n")
            
            for req in content['non_functional_requirements']:
                md.append(f"### {req.get('id', 'NFR-XXX')}: {req.get('title', '')} ({req.get('category', '')})\n")
                md.append(f"{req.get('description', '')}\n\n")
        
        # User Stories
        if 'user_stories' in content and content['user_stories']:
            md.append("## 4. User Stories\n")
            
            for us in content['user_stories']:
                md.append(f"### {us.get('id', 'US-XXX')}\n")
                md.append(f"As a **{us.get('as_a', 'user')}**, I want **{us.get('i_want', '')}**, so that **{us.get('so_that', '')}**\n\n")
                
                if 'acceptance_criteria' in us and us['acceptance_criteria']:
                    md.append("**Acceptance Criteria:**\n")
                    for ac in us['acceptance_criteria']:
                        md.append(f"- {ac}\n")
                    md.append("\n")
        
        # Constraints
        if 'constraints' in content and content['constraints']:
            md.append("## 5. Constraints\n")
            for constraint in content['constraints']:
                md.append(f"- {constraint}\n")
            md.append("\n")
        
        # Assumptions
        if 'assumptions' in content and content['assumptions']:
            md.append("## 6. Assumptions\n")
            for assumption in content['assumptions']:
                md.append(f"- {assumption}\n")
        
        return "".join(md).encode('utf-8'), "text/markdown"
    
    async def generate_wireframe_svg(self, wireframe_data: Dict[str, Any]) -> str:
        """Generate SVG from wireframe data."""
        # Handle None or empty data
        if not wireframe_data:
            wireframe_data = {}
            
        width = wireframe_data.get('width', 375)
        height = wireframe_data.get('height', 812)
        elements = wireframe_data.get('elements', [])
        
        # Scale down for thumbnail display (max 300px width)
        scale = min(1, 300 / width)
        scaled_width = int(width * scale)
        scaled_height = int(height * scale)
        
        dwg = svgwrite.Drawing(size=(f"{scaled_width}px", f"{scaled_height}px"))
        
        # Add viewBox to enable scaling
        dwg['viewBox'] = f"0 0 {width} {height}"
        
        # Background
        dwg.add(dwg.rect(insert=(0, 0), size=(width, height), fill='#f9fafb', stroke='#e5e7eb'))
        
        for elem in elements:
            elem_type = elem.get('type', 'text')
            x = elem.get('x', 0)
            y = elem.get('y', 0)
            w = elem.get('width', 100)
            h = elem.get('height', 40)
            label = elem.get('label', '')
            
            if elem_type == 'header':
                dwg.add(dwg.rect(insert=(x, y), size=(w, h), fill='#6366f1'))
                dwg.add(dwg.text(label, insert=(x + 10, y + h/2 + 5), fill='white', font_size='16px', font_weight='bold'))
            
            elif elem_type == 'button':
                dwg.add(dwg.rect(insert=(x, y), size=(w, h), fill='#6366f1', rx=8, ry=8))
                dwg.add(dwg.text(label, insert=(x + w/2, y + h/2 + 5), fill='white', font_size='14px', text_anchor='middle'))
            
            elif elem_type == 'input':
                dwg.add(dwg.rect(insert=(x, y), size=(w, h), fill='white', stroke='#d1d5db', rx=6, ry=6))
                dwg.add(dwg.text(label, insert=(x + 10, y + h/2 + 5), fill='#9ca3af', font_size='14px'))
            
            elif elem_type == 'card':
                dwg.add(dwg.rect(insert=(x, y), size=(w, h), fill='white', stroke='#e5e7eb', rx=8, ry=8))
                dwg.add(dwg.text(label, insert=(x + 10, y + 25), fill='#374151', font_size='14px', font_weight='bold'))
            
            elif elem_type == 'text':
                dwg.add(dwg.text(label, insert=(x, y + 20), fill='#374151', font_size='14px'))
            
            elif elem_type == 'image':
                dwg.add(dwg.rect(insert=(x, y), size=(w, h), fill='#e5e7eb', stroke='#d1d5db'))
                dwg.add(dwg.line(start=(x, y), end=(x + w, y + h), stroke='#d1d5db'))
                dwg.add(dwg.line(start=(x + w, y), end=(x, y + h), stroke='#d1d5db'))
            
            elif elem_type == 'nav':
                dwg.add(dwg.rect(insert=(x, y), size=(w, h), fill='#f3f4f6', stroke='#e5e7eb'))
            
            elif elem_type == 'list':
                dwg.add(dwg.rect(insert=(x, y), size=(w, h), fill='white', stroke='#e5e7eb', rx=8, ry=8))
                # Add list items
                for i in range(min(5, h // 50)):
                    item_y = y + 20 + i * 50
                    dwg.add(dwg.rect(insert=(x + 10, item_y), size=(w - 20, 40), fill='#f9fafb', rx=4, ry=4))
            
            elif elem_type == 'footer':
                dwg.add(dwg.rect(insert=(x, y), size=(w, h), fill='#f3f4f6', stroke='#e5e7eb'))
            
            elif elem_type == 'icon':
                dwg.add(dwg.circle(center=(x + w/2, y + h/2), r=min(w, h)/2, fill='#9ca3af'))
            
            elif elem_type == 'divider':
                dwg.add(dwg.line(start=(x, y), end=(x + w, y), stroke='#e5e7eb', stroke_width=1))
        
        return dwg.tostring()
    
    async def generate_flow_svg(self, flow_data: Dict[str, Any]) -> str:
        """Generate SVG from user flow data."""
        nodes = flow_data.get('nodes', [])
        edges = flow_data.get('edges', [])
        
        # Handle empty flow data
        if not nodes:
            # Return a simple placeholder SVG
            dwg = svgwrite.Drawing(size=("300px", "100px"))
            dwg.add(dwg.rect(insert=(0, 0), size=(300, 100), fill='#f9fafb', stroke='#e5e7eb'))
            dwg.add(dwg.text('No flow data available', insert=(150, 55), fill='#6b7280', font_size='14px', text_anchor='middle'))
            return dwg.tostring()
        
        # Calculate canvas size
        max_x = max([n.get('x', 0) for n in nodes], default=100) + 200
        max_y = max([n.get('y', 0) for n in nodes], default=100) + 100
        
        dwg = svgwrite.Drawing(size=(f"{max_x}px", f"{max_y}px"))
        
        # Add arrow marker definition
        marker = dwg.marker(id='arrow', insert=(10, 5), size=(10, 10), orient='auto')
        marker.add(dwg.path(d='M0,0 L10,5 L0,10 Z', fill='#6b7280'))
        dwg.defs.add(marker)
        
        # Draw edges first
        node_positions = {n['id']: (n.get('x', 0), n.get('y', 0)) for n in nodes}
        
        for edge in edges:
            source = edge.get('source', '')
            target = edge.get('target', '')
            label = edge.get('label', '')
            
            if source in node_positions and target in node_positions:
                sx, sy = node_positions[source]
                tx, ty = node_positions[target]
                
                # Add offset for node center
                sx += 60
                sy += 25
                tx += 60
                ty += 25
                
                dwg.add(dwg.line(start=(sx, sy), end=(tx, ty), stroke='#6b7280', stroke_width=2, marker_end='url(#arrow)'))
                
                if label:
                    mid_x = (sx + tx) / 2
                    mid_y = (sy + ty) / 2
                    dwg.add(dwg.text(label, insert=(mid_x, mid_y - 5), fill='#6b7280', font_size='12px', text_anchor='middle'))
        
        # Draw nodes
        for node in nodes:
            node_type = node.get('type', 'screen')
            x = node.get('x', 0)
            y = node.get('y', 0)
            label = node.get('label', '')
            
            if node_type == 'start':
                dwg.add(dwg.circle(center=(x + 60, y + 25), r=20, fill='#10b981'))
                dwg.add(dwg.text('Start', insert=(x + 60, y + 30), fill='white', font_size='12px', text_anchor='middle'))
            
            elif node_type == 'end':
                dwg.add(dwg.circle(center=(x + 60, y + 25), r=20, fill='#ef4444'))
                dwg.add(dwg.text('End', insert=(x + 60, y + 30), fill='white', font_size='12px', text_anchor='middle'))
            
            elif node_type == 'decision':
                points = [(x + 60, y), (x + 120, y + 25), (x + 60, y + 50), (x, y + 25)]
                dwg.add(dwg.polygon(points=points, fill='#f59e0b', stroke='#d97706'))
                dwg.add(dwg.text(label, insert=(x + 60, y + 30), fill='white', font_size='11px', text_anchor='middle'))
            
            elif node_type == 'action':
                dwg.add(dwg.rect(insert=(x, y), size=(120, 50), fill='#8b5cf6', rx=25, ry=25))
                dwg.add(dwg.text(label, insert=(x + 60, y + 30), fill='white', font_size='12px', text_anchor='middle'))
            
            else:  # screen
                dwg.add(dwg.rect(insert=(x, y), size=(120, 50), fill='#6366f1', rx=8, ry=8))
                dwg.add(dwg.text(label, insert=(x + 60, y + 30), fill='white', font_size='12px', text_anchor='middle'))
        
        return dwg.tostring()
    
    async def generate_prototype_html(self, prototype_data: Dict[str, Any], project_name: str) -> str:
        """Generate interactive HTML prototype."""
        screens = prototype_data.get('screens', [])
        start_screen = prototype_data.get('start_screen', '')
        theme = prototype_data.get('theme', {})
        settings = prototype_data.get('settings', {})
        
        primary_color = theme.get('primary_color', '#6366f1')
        bg_color = theme.get('background', '#ffffff')
        text_color = theme.get('text', '#111827')
        animations = settings.get('animations', True)
        transition = settings.get('transition_duration', 300)
        
        screens_json = json.dumps(screens)
        
        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{project_name} - Prototype</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, sans-serif;
            background: #1f2937;
            min-height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
            padding: 20px;
        }}
        
        .device-frame {{
            background: #000;
            border-radius: 40px;
            padding: 12px;
            box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.5);
        }}
        
        .screen-container {{
            width: 375px;
            height: 812px;
            background: {bg_color};
            border-radius: 30px;
            overflow: hidden;
            position: relative;
        }}
        
        .screen {{
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            opacity: 0;
            pointer-events: none;
            transition: opacity {transition}ms ease-in-out{', transform ' + str(transition) + 'ms ease-in-out' if animations else ''};
            {('transform: translateX(20px);' if animations else '')}
        }}
        
        .screen.active {{
            opacity: 1;
            pointer-events: auto;
            transform: translateX(0);
        }}
        
        .element {{
            position: absolute;
            display: flex;
            align-items: center;
            justify-content: center;
        }}
        
        .element-header {{
            background: {primary_color};
            color: white;
            font-weight: 600;
            font-size: 18px;
            padding-left: 16px;
            justify-content: flex-start;
        }}
        
        .element-button {{
            background: {primary_color};
            color: white;
            border-radius: 8px;
            font-weight: 500;
            cursor: pointer;
            transition: transform 0.1s, opacity 0.1s;
        }}
        
        .element-button:hover {{
            opacity: 0.9;
        }}
        
        .element-button:active {{
            transform: scale(0.98);
        }}
        
        .element-input {{
            background: white;
            border: 1px solid #d1d5db;
            border-radius: 8px;
            padding: 0 12px;
            color: #9ca3af;
            justify-content: flex-start;
        }}
        
        .element-text {{
            color: {text_color};
            font-size: 14px;
            justify-content: flex-start;
            padding: 0 16px;
        }}
        
        .element-card {{
            background: white;
            border: 1px solid #e5e7eb;
            border-radius: 12px;
            flex-direction: column;
            padding: 16px;
            justify-content: flex-start;
            align-items: flex-start;
        }}
        
        .element-image {{
            background: linear-gradient(135deg, #e5e7eb 25%, #d1d5db 25%, #d1d5db 50%, #e5e7eb 50%, #e5e7eb 75%, #d1d5db 75%);
            background-size: 20px 20px;
        }}
        
        .element-list {{
            background: white;
            border: 1px solid #e5e7eb;
            border-radius: 12px;
            flex-direction: column;
            padding: 8px;
            gap: 8px;
        }}
        
        .nav-dots {{
            position: absolute;
            bottom: 20px;
            left: 50%;
            transform: translateX(-50%);
            display: flex;
            gap: 8px;
        }}
        
        .nav-dot {{
            width: 8px;
            height: 8px;
            border-radius: 50%;
            background: #d1d5db;
            cursor: pointer;
            transition: background 0.2s;
        }}
        
        .nav-dot.active {{
            background: {primary_color};
        }}
        
        .back-button {{
            position: absolute;
            top: 20px;
            left: 20px;
            background: rgba(0,0,0,0.1);
            border: none;
            border-radius: 50%;
            width: 36px;
            height: 36px;
            cursor: pointer;
            display: flex;
            align-items: center;
            justify-content: center;
            z-index: 100;
        }}
        
        .back-button svg {{
            width: 20px;
            height: 20px;
            fill: {text_color};
        }}
    </style>
</head>
<body>
    <div class="device-frame">
        <div class="screen-container" id="screens">
            <!-- Screens will be generated here -->
        </div>
        <div class="nav-dots" id="navDots"></div>
    </div>
    
    <script>
        const screensData = {screens_json};
        const startScreen = "{start_screen}";
        let currentScreenIndex = 0;
        let screenHistory = [];
        
        function init() {{
            const container = document.getElementById('screens');
            const navDots = document.getElementById('navDots');
            
            screensData.forEach((screen, index) => {{
                // Create screen element
                const screenEl = document.createElement('div');
                screenEl.className = 'screen' + (screen.id === startScreen || index === 0 ? ' active' : '');
                screenEl.id = screen.id;
                
                // Add elements
                if (screen.elements) {{
                    screen.elements.forEach(elem => {{
                        const elemEl = document.createElement('div');
                        elemEl.className = 'element element-' + elem.type;
                        elemEl.style.left = elem.x + 'px';
                        elemEl.style.top = elem.y + 'px';
                        elemEl.style.width = elem.width + 'px';
                        elemEl.style.height = elem.height + 'px';
                        elemEl.textContent = elem.label || '';
                        
                        // Add click handlers for interactive elements
                        if (elem.type === 'button') {{
                            elemEl.onclick = () => {{
                                const interaction = screen.interactions?.find(i => i.element_id === elem.id);
                                if (interaction && interaction.target) {{
                                    navigateTo(interaction.target);
                                }} else {{
                                    // Navigate to next screen
                                    navigateToIndex((currentScreenIndex + 1) % screensData.length);
                                }}
                            }};
                        }}
                        
                        screenEl.appendChild(elemEl);
                    }});
                }}
                
                // Add back button for non-first screens
                if (index > 0) {{
                    const backBtn = document.createElement('button');
                    backBtn.className = 'back-button';
                    backBtn.innerHTML = '<svg viewBox="0 0 24 24"><path d="M20 11H7.83l5.59-5.59L12 4l-8 8 8 8 1.41-1.41L7.83 13H20v-2z"/></svg>';
                    backBtn.onclick = () => goBack();
                    screenEl.appendChild(backBtn);
                }}
                
                container.appendChild(screenEl);
                
                // Create nav dot
                const dot = document.createElement('div');
                dot.className = 'nav-dot' + (index === 0 ? ' active' : '');
                dot.onclick = () => navigateToIndex(index);
                navDots.appendChild(dot);
            }});
            
            // Find start screen index
            currentScreenIndex = screensData.findIndex(s => s.id === startScreen);
            if (currentScreenIndex < 0) currentScreenIndex = 0;
        }}
        
        function navigateTo(screenId) {{
            const index = screensData.findIndex(s => s.id === screenId);
            if (index >= 0) {{
                navigateToIndex(index);
            }}
        }}
        
        function navigateToIndex(index) {{
            if (index === currentScreenIndex) return;
            
            screenHistory.push(currentScreenIndex);
            
            // Update screens
            document.querySelectorAll('.screen').forEach((s, i) => {{
                s.classList.toggle('active', i === index);
            }});
            
            // Update dots
            document.querySelectorAll('.nav-dot').forEach((d, i) => {{
                d.classList.toggle('active', i === index);
            }});
            
            currentScreenIndex = index;
        }}
        
        function goBack() {{
            if (screenHistory.length > 0) {{
                const prevIndex = screenHistory.pop();
                
                document.querySelectorAll('.screen').forEach((s, i) => {{
                    s.classList.toggle('active', i === prevIndex);
                }});
                
                document.querySelectorAll('.nav-dot').forEach((d, i) => {{
                    d.classList.toggle('active', i === prevIndex);
                }});
                
                currentScreenIndex = prevIndex;
            }}
        }}
        
        init();
    </script>
</body>
</html>"""
        
        return html

