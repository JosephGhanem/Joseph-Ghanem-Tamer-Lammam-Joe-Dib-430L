"""Build Joe's review draft in Word with real evidence images, never credentials."""
import json
import re
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'_local/report-python'))
from docx import Document
from docx.shared import Inches, Pt
from docx.oxml import OxmlElement
from docx.oxml.ns import qn


def main():
    document=Document()
    document.core_properties.title='Services 7–9 report contribution draft (Joe Dib)'
    document.core_properties.author='Joe Dib; AI assistance disclosed'
    normal=document.styles['Normal']; normal.font.name='Calibri'; normal.font.size=Pt(11)
    section=document.sections[0]
    section.header.paragraphs[0].text='Security Incident Detection and Response Management — Joe Dib — Review draft'
    footer=section.footer.paragraphs[0]
    footer.add_run('Joe Dib — Page ')
    field=OxmlElement('w:fldSimple'); field.set(qn('w:instr'),'PAGE'); footer._p.append(field)
    document.add_heading('Services 7–9: Report Contribution',0)
    document.add_paragraph('Joe Dib | Team: Joseph Ghanem, Tamer Lammam, Joe Dib | October 16, 2026')
    document.add_paragraph('AI-assisted review draft. Codex authored and executed this material. Joe must review, adapt, explain, and personally demonstrate the work. This is not the final common report and is not a claim of independent student implementation.')
    document.add_paragraph('Repository: https://github.com/JosephGhanem/Joseph-Ghanem-Tamer-Lammam-Joe-Dib-430L | Branch: joe-services')
    document.add_heading('Contents (Joe Dib)',1)
    toc=OxmlElement('w:fldSimple'); toc.set(qn('w:instr'),'TOC \\o "1-2" \\h \\z \\u'); document.add_paragraph()._p.append(toc)
    document.add_paragraph('In Word, update the table of contents to populate page numbers after integrating these sections into the common team report.')
    source=(ROOT/'docs/joe-report-contribution.md').read_text()
    for line in source.splitlines():
        if line.startswith('# '):
            continue
        if line.startswith('## '):
            document.add_heading(line[3:],1)
        elif line.strip():
            clean=re.sub(r'\[([^]]+)\]\(([^)]+)\)',r'\1 (\2)',line).replace('`','')
            document.add_paragraph(clean[2:] if clean.startswith('- ') else clean,style='List Bullet' if clean.startswith('- ') else None)
    document.add_page_break()
    document.add_heading('Actual API Execution Figures (Joe Dib)',1)
    document.add_paragraph('The following are unmodified crops from the running Swagger UI. They show actual requests and responses, not Postman desktop. Newman executed the separate collection. Tokens and successful-login response bodies remain private. Complete galleries and raw manifests are in docs/evidence/joe-services and docs/evidence/joe-runtime.')
    manifest=json.loads((ROOT/'docs/evidence/joe-services/manifest.json').read_text())
    selected=['Create vulnerability','Reject CVSS outside range','Reject skipped vulnerability transition',
              'Advance vulnerability to Resolved','Reject employee vulnerability access','Create Security Alert',
              'Mark notification read','Reject another user’s notification access','Add response step 1',
              'Reject out-of-order execution','Step 2 Completed','Retrieve playbook with history',
              'Generate integrated vulnerability report']
    for index,title in enumerate(selected,1):
        record=next(r for r in manifest['captures'] if r['caption']=='Joe Dib — '+title)
        document.add_heading(f'Figure {index}: {record["caption"]}',2)
        document.add_paragraph(f'{record["method"]} {record["route"]} — HTTP {record["status"]} — {record["captured_at"]}')
        if record.get('request_file'):
            document.add_picture(str(ROOT/'docs/evidence/joe-services'/record['request_file']),width=Inches(6))
        document.add_picture(str(ROOT/'docs/evidence/joe-services'/record['response_file']),width=Inches(6))
    document.add_heading('PostgreSQL Evidence (Joe Dib)',1)
    document.add_paragraph('These are Chrome views of real SQLAlchemy query results exported from the project PostgreSQL database. The simple query viewer is labeled; it does not imitate pgAdmin. Raw SELECT statements and rows are in docs/evidence/joe-runtime/database.json.')
    for label in ['vulnerabilities','notifications','response-actions','action-history','delivery']:
        document.add_heading('Joe Dib — PostgreSQL '+label,2)
        document.add_picture(str(ROOT/'docs/evidence/joe-runtime'/(label+'.png')),width=Inches(6))
    path=ROOT/'docs/Joe-Dib-report-contribution-draft.docx'
    document.save(path)
    print('Exported Word contribution draft with 18 evidence figures and disclosed AI assistance.')


if __name__=='__main__':
    main()
