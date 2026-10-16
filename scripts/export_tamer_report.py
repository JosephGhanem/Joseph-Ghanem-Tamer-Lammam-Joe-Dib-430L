"""Build Tamer's editable Word contribution draft from real, attributed evidence."""
import html
import json
import re
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'_local/report-python'),str(ROOT/'_local/browser-python')]
from docx import Document
from docx.image.image import Image
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt
from playwright.sync_api import sync_playwright

from services.audit_logging.models import AuditLog, AuditReceipt
from services.threat_intelligence.models import Threat
from shared.models import User


def diagram():
    def card(model,x,y,width,title,fields=None,note=''):
        columns=[c for c in model.__table__.columns if fields is None or c.name in fields]
        height=58+24*len(columns)+(34 if note else 10)
        parts=[f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="8" fill="white" stroke="#b8c8d7"/>',
               f'<rect x="{x}" y="{y}" width="{width}" height="38" rx="8" fill="#193b56"/>',
               f'<text x="{x+14}" y="{y+25}" fill="white" font-size="17">{html.escape(title)}</text>']
        for index,column in enumerate(columns):
            flag=' PK' if column.primary_key else (' FK' if column.foreign_keys else '')
            label=column.name+' : '+str(column.type)+flag
            parts.append(f'<text x="{x+14}" y="{y+61+24*index}" font-family="monospace" font-size="13">{html.escape(label)}</text>')
        if note:
            parts.append(f'<text x="{x+14}" y="{y+height-15}" font-size="12" fill="#475569">{html.escape(note)}</text>')
        return ''.join(parts)
    svg='<svg xmlns="http://www.w3.org/2000/svg" width="1160" height="680" viewBox="0 0 1160 680"><rect width="1160" height="680" fill="#f4f7fa"/><g font-family="Arial,sans-serif" fill="#163047">'
    svg+='<text x="20" y="32" font-size="23">Database relationships (Tamer Lammam)</text><text x="20" y="57" font-size="14">Diagram generated from the actual SQLAlchemy models; execution evidence is provided separately.</text>'
    svg+=card(User,20,100,250,'users (reference)',fields=['id'],note='Known actor reference')
    svg+=card(AuditLog,380,100,370,'logs',note='Nullable actor FK; UPDATE blocked')
    svg+=card(Threat,20,320,330,'threats',note='UNIQUE(threat_type, threat_value)')
    svg+=card(AuditReceipt,800,100,335,'audit_receipts',note='Retained after log deletion')
    svg+='<path d="M270 158 H380" stroke="#2563a6" stroke-width="3"/><text x="282" y="148" font-size="12">user_id FK</text>'
    svg+='<path d="M800 214 H765 V365 H750" stroke="#64748b" stroke-width="2" stroke-dasharray="7 5" fill="none"/><text x="795" y="315" font-size="13">log_id: historical reference</text><text x="795" y="337" font-size="13">No FK: receipts survive deletion</text>'
    svg+='<text x="20" y="653" font-size="14">Solid line: actual foreign key (RESTRICT). Dashed line: historical ID only. Users table shown partially.</text></g></svg>'
    (ROOT/'docs/tamer-database-diagram.svg').write_text(svg)
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless=True)
        try:
            page=browser.new_page(viewport={'width':1160,'height':680},device_scale_factor=1)
            page.set_content(svg)
            page.locator('svg').screenshot(path=str(ROOT/'docs/tamer-database-diagram.png'))
        finally:
            browser.close()


def main():
    diagram()
    document=Document()
    document.core_properties.title='Services 4–6 report contribution draft (Tamer Lammam)'
    document.core_properties.author='Tamer Lammam; Codex assistance disclosed'
    document.styles['Normal'].font.name='Calibri'
    document.styles['Normal'].font.size=Pt(11)
    section=document.sections[0]
    section.header.paragraphs[0].text='Tamer Lammam — Security Incident Detection and Response Management — Review draft'
    footer=section.footer.paragraphs[0];footer.add_run('Tamer Lammam — Page ')
    field=OxmlElement('w:fldSimple');field.set(qn('w:instr'),'PAGE');footer._p.append(field)
    document.add_heading('Services 4–6: Report Contribution (Tamer Lammam)',0)
    document.add_paragraph('Team: Joseph Ghanem, Tamer Lammam, Joe Dib | October 16, 2026')
    document.add_paragraph('AI-assisted review draft. Codex authored the implementation and this draft with Tamer’s input on validation and permissions. Tamer must review, adapt, understand, and personally demonstrate the work under the course rules. This is an assigned contribution for integration into the common report, not a claim of independent authorship or final submission readiness.')
    document.add_heading('Contents (Tamer Lammam)',1)
    toc=OxmlElement('w:fldSimple');toc.set(qn('w:instr'),'TOC \\o "1-2" \\h \\z \\u');document.add_paragraph()._p.append(toc)
    document.add_paragraph('Update the table of contents in Word after merging these sections into the common report.')
    def clean(text):
        return re.sub(r'\[([^]]+)\]\(([^)]+)\)',r'\1 (\2)',text).replace('`','')
    lines=(ROOT/'docs/tamer-implementation.md').read_text().splitlines()
    index=0
    while index<len(lines):
        line=lines[index];index+=1
        if line.startswith('# '):
            continue
        if line.startswith('```'):
            language=line[3:];block=[]
            while index<len(lines) and not lines[index].startswith('```'):
                block.append(lines[index]);index+=1
            index+=1
            if language=='mermaid':
                document.add_picture(str(ROOT/'docs/tamer-database-diagram.png'),width=Inches(6.2))
                document.add_paragraph('Tamer Lammam — Schema diagram drawn from actual model metadata. This diagram explains structure; the runtime JSON and SQL export provide separate database execution evidence.')
            else:
                paragraph=document.add_paragraph('\n'.join(block),style='No Spacing')
                for run in paragraph.runs:
                    run.font.name='Consolas';run.font.size=Pt(9)
        elif line.startswith('|'):
            rows=[line]
            while index<len(lines) and lines[index].startswith('|'):
                rows.append(lines[index]);index+=1
            parsed=[[clean(c.strip()) for c in row.strip('|').split('|')] for row in rows if not re.fullmatch(r'[| :\-]+',row)]
            table=document.add_table(rows=0,cols=max(map(len,parsed)));table.style='Table Grid'
            for row in parsed:
                cells=table.add_row().cells
                for cell,value in zip(cells,row):cell.text=value
        elif line.startswith('## '):
            document.add_heading(line[3:],1)
        elif line.strip():
            document.add_paragraph(clean(line[2:] if line.startswith('- ') else line),style='List Bullet' if line.startswith('- ') else None)
    document.add_page_break()
    document.add_heading('Actual API execution figures (Tamer Lammam)',1)
    document.add_paragraph('Actual Swagger executions in Tamer’s environment. These are application screenshots, not Postman desktop screenshots. Newman separately executed the collection. Bearer tokens remain outside the response crops. No screenshots or response values are fabricated.')
    manifest=json.loads((ROOT/'docs/evidence/tamer-services/manifest.json').read_text())
    for number,record in enumerate(manifest['captures'],1):
        document.add_heading(f'Figure {number}: {record["caption"]}',2)
        document.add_paragraph(f'{record["method"]} {record["route"]} — {record["role"]} — HTTP {record["status"]} — {record["captured_at"]}')
        for key in ['request_file','response_file']:
            if record.get(key):
                path=ROOT/'docs/evidence/tamer-services'/record[key]
                image=Image.from_file(str(path))
                ratio=min(6.2/image.px_width,6.3/image.px_height)
                document.add_picture(str(path),width=Inches(image.px_width*ratio))
    output=ROOT/'docs/Tamer-Lammam-report-contribution-draft.docx'
    document.save(output)
    print('Exported Tamer Word contribution draft with schema diagram, 25 real execution cases, and disclosed AI assistance.')


if __name__=='__main__':
    main()
