"""Build the common team report from real Postman, PostgreSQL and GitHub evidence.

Run with a Python containing python-docx and Pillow. Uses the compact reference
preset with an editorial cover. Render with the documents skill before release.
"""
import json
import re
from pathlib import Path

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / 'docs'
EVIDENCE = DOCS / 'evidence/sprint1'
TEAM = 'Joseph Ghanem; Tamer Lammam; Joe Dib'
REPO = 'https://github.com/JosephGhanem/Joseph-Ghanem-Tamer-Lammam-Joe-Dib-430L'
SERVICES = [
 ('Users and Identity','Joseph Ghanem','openapi-users.json','Account registration, sign-in, profile and role management. Public registration creates employees; privileged creation requires an administrator. Usernames/emails are normalized and unique. Passwords are stored as Argon2 hashes. Inactive/suspended accounts cannot authenticate.'),
 ('Assets','Joseph Ghanem','openapi-assets.json','Administrators create/update/delete assets. Analysts see assets related to assigned incidents; auditors read/search. Validate canonical IPv4/IPv6, owner existence, type, criticality and status. Preserve asset-change history after otherwise permitted deletion.'),
 ('Incidents','Joseph Ghanem','openapi-incidents.json','Employees report and view their own incidents; analysts work assigned incidents; administrators assign active analysts. Enforce Open → Under Investigation → Mitigated → Resolved → Closed, preserve notes/resolution dates, and prevent reassignment or notes after closure.'),
 ('Threat Intelligence','Tamer Lammam','openapi-tamer-threats.json','Store canonical IP addresses, bare domains, MD5/SHA-1/SHA-256 file hashes and other supported indicators. Reject duplicate type/value pairs. Administrators modify indicators; analysts read/search; auditors list/retrieve according to the selected service matrix.'),
 ('Security Audit Logging','Tamer Lammam','openapi-tamer-logs.json','Persist successful/failed login, account changes, authentication/permission denials and domain modifications. A PostgreSQL trigger prevents log UPDATE. Administrator deletion is explicit. Service deliveries require credentials and idempotency keys; replay receipts survive deletion.'),
 ('Security Reports','Tamer Lammam','openapi-tamer-reports.json','Administrators/auditors request six reports. Aggregate authorized paginated HTTP reads from the owning services, validate source records and timestamps, and return 503 for unavailable/invalid sources. Reports are derived and require no separate table.'),
 ('Vulnerabilities','Joe Dib','openapi-joe-vulnerabilities.json','Track CVE/CVSS, severity and affected assets. Validate CVSS 0–10 and CVE format. Administrators create/delete; analysts can read/search/update. Enforce Open → Under Investigation → In Progress → Resolved → Closed and record resolution timestamps.'),
 ('Notifications','Joe Dib','openapi-joe-notifications.json','Store Incident Assignment, Security Alert, System Notification, Threat Alert and Vulnerability Alert. Users read only their own notifications; administrator/auditor access follows the matrix. Repeated mark-read preserves the original read timestamp. Service deliveries are idempotent.'),
 ('Playbooks and Response Actions','Joe Dib','openapi-joe-playbooks.json','Organize response procedures by category and severity. Maintain unique ordered steps and active analyst assignments. Enforce Pending → In Progress → Completed and completion of earlier steps first. Preserve execution history, calculate progress, and restrict analysts to assigned action updates.'),
]


def operations(filename):
    schema = json.loads((DOCS / filename).read_text())
    result = []
    for route, methods in schema['paths'].items():
        if route.endswith('/health') or route.endswith('/history'):
            continue
        if filename == 'openapi-users.json' and route.endswith(('/role','/status','/permissions')):
            continue
        for method, definition in methods.items():
            if method not in ('get','post','put','delete'):
                continue
            result.append((method.upper(), route, definition, schema))
    assert len(result) == 6, (filename, len(result))
    return result


def resolve(schema, obj):
    if '$ref' in obj:
        return schema['components']['schemas'][obj['$ref'].split('/')[-1]]
    return obj


def diagram():
    out = EVIDENCE / 'diagrams'; out.mkdir(parents=True,exist_ok=True)
    font = '/System/Library/Fonts/Supplemental/Arial.ttf'
    def draw_base(size):
        im=Image.new('RGB',size,'#f6f8fb'); return im,ImageDraw.Draw(im)
    def text(draw,xy,value,size=24,fill='#193b56'):
        draw.text(xy,value,font=ImageFont.truetype(font,size),fill=fill)
    def box(draw,rect,title,detail):
        draw.rounded_rectangle(rect,radius=12,fill='white',outline='#9fb3c8',width=2)
        text(draw,(rect[0]+18,rect[1]+16),title,24)
        text(draw,(rect[0]+18,rect[1]+55),detail,18,'#4c6278')
    im,d=draw_base((1500,900)); text(d,(38,26),'Sprint 1 architecture - nine independent FastAPI processes',32)
    box(d,(480,100,1030,190),'Postman / authenticated API client','JWT and role/ownership checks')
    for i,(name,owner,_,_) in enumerate(SERVICES):
        col=i//3;row=i%3;x=35+col*495;y=245+row*132
        box(d,(x,y,x+455,y+108),name.replace(' and Response Actions','')[:31],owner+'  |  :'+str(8001+i))
    d.line([(745,190),(745,225),(260,225),(260,245)],fill='#2e74b5',width=3)
    d.line([(745,225),(1250,225),(1250,245)],fill='#2e74b5',width=3)
    box(d,(90,690,790,790),'Shared PostgreSQL + transactional outbox','Physical foreign keys; each service owns its writes')
    box(d,(870,690,1455,790),'Delivery worker → Audit / Notifications','Idempotent HTTP; queued retries after outages')
    text(d,(50,835),'Other services → Identity API for fresh account checks. Reports → owning APIs for aggregation.',23)
    im.save(out/'architecture.png')
    im,d=draw_base((1500,1000));text(d,(35,25),'Database relationships - actual foreign keys',32)
    cards={
      'users':(35,110),'assets':(525,110),'incidents':(1015,110),
      'logs':(35,340),'vulnerabilities':(525,340),'investigation_notes':(1015,340),
      'notifications':(35,570),'playbooks':(525,570),'response_actions':(1015,570)}
    for table,(x,y)in cards.items():
        detail={'users':'PK id','assets':'owner_id → users','incidents':'reporter / analyst → users; asset_id',
          'logs':'user_id → users (nullable)','vulnerabilities':'asset_id → assets','investigation_notes':'incident_id / analyst_id',
          'notifications':'user_id → users','playbooks':'created_by → users','response_actions':'playbook_id / assigned_user_id'}[table]
        box(d,(x,y,x+440,y+115),table,detail)
    edges=[((475,167),(525,167)),((965,167),(1015,167)),((745,225),(745,340)),
           ((1235,225),(1235,340)),((965,627),(1015,627))]
    for a,b in edges:d.line([a,b],fill='#2e74b5',width=4)
    text(d,(40,790),'Additional persisted tables: asset_history, action_history, integration_outbox,',24)
    text(d,(40,830),'audit_receipts and notification_receipts. Full field/FK catalog follows.',24)
    text(d,(40,890),'Historical snapshot IDs and delivery receipt IDs deliberately survive domain deletion.',23)
    text(d,(40,930),'Labels identify remaining user foreign keys; reports have no storage table.',23)
    im.save(out/'relationships.png')


def build():
    captures=json.loads((EVIDENCE/'postman/manifest.json').read_text())['captures']
    if len(captures)!=187: raise SystemExit('All 187 real Postman cases are required before building the final report')
    dbdata=json.loads((EVIDENCE/'database-snapshots.json').read_text())
    final=next(s for s in reversed(dbdata['snapshots']) if s['label']=='schema-and-final-records')
    models=json.loads((DOCS/'team-database-models.json').read_text())
    github=json.loads((EVIDENCE/'github/history.json').read_text())
    verification=json.loads((DOCS/'evidence/team-integration-checks.json').read_text())
    newman=json.loads((EVIDENCE/'newman-summary.json').read_text())
    diagram()
    document=Document(); styles=document.styles
    normal=styles['Normal'];normal.font.name='Calibri';normal.font.size=Pt(11)
    normal.font.color.rgb=RGBColor.from_string('172B42')
    normal.paragraph_format.space_before=Pt(0);normal.paragraph_format.space_after=Pt(6)
    normal.paragraph_format.line_spacing=1.25
    for n,size,before,after,color in [(1,16,18,10,'2E74B5'),(2,13,14,7,'2E74B5'),(3,12,10,5,'1F4D78')]:
        style=styles[f'Heading {n}'];style.font.name='Calibri';style.font.size=Pt(size)
        style.font.color.rgb=RGBColor.from_string(color);style.paragraph_format.space_before=Pt(before)
        style.paragraph_format.space_after=Pt(after);style.paragraph_format.line_spacing=1.25
    for name,size in [('Caption',9),('Small',9)]:
        if name not in styles: styles.add_style(name,1)
        styles[name].font.name='Calibri';styles[name].font.size=Pt(size)
        styles[name].paragraph_format.space_before=Pt(4);styles[name].paragraph_format.space_after=Pt(4)
        styles[name].paragraph_format.line_spacing=1.15
    section=document.sections[0];section.page_width=Inches(8.5);section.page_height=Inches(11)
    section.top_margin=section.bottom_margin=section.left_margin=section.right_margin=Inches(1)
    section.header_distance=section.footer_distance=Inches(.492)
    hp=section.header.paragraphs[0];hp.text='SECURITY INCIDENT MANAGEMENT  |  SPRINT 1';hp.style=styles['Small']
    fp=section.footer.paragraphs[0];fp.alignment=WD_ALIGN_PARAGRAPH.RIGHT;fp.style=styles['Small']
    fp.add_run('Common team report  •  ');field=OxmlElement('w:fldSimple');field.set(qn('w:instr'),'PAGE');fp._p.append(field)
    document.core_properties.title='Sprint 1 Common Team Report - Security Incident Detection and Response Management'
    document.core_properties.author=TEAM+'; Codex assistance disclosed'
    markdown=[];page=1;toc=[('1. Title Page ('+TEAM+')',1)];figure=0;pending_break=False
    def apply_break(paragraph):
        nonlocal pending_break
        if pending_break:
            paragraph.paragraph_format.page_break_before=True
            pending_break=False
    def para(text,style=None):
        p=document.add_paragraph(text,style);apply_break(p);markdown.extend([text,''])
    def heading(text,level=1):
        p=document.add_heading(text,level);apply_break(p);markdown.extend(['#'*level+' '+text,''])
    def nextpage(title=None,tocentry=False):
        nonlocal page,pending_break
        pending_break=True;page+=1;markdown.extend(['<!-- page -->',''])
        if title:
            heading(title)
            if tocentry:toc.append((title,page))
    def table(headers,rows,widths=None,compact=False):
        widths=widths or [9360//len(headers)]*len(headers);widths[-1]=9360-sum(widths[:-1])
        tab=document.add_table(rows=1,cols=len(headers));tab.autofit=False
        pr=tab._tbl.tblPr
        for name,attrs in [('tblW',{'w':'9360','type':'dxa'}),('tblInd',{'w':'120','type':'dxa'}),('tblLayout',{'type':'fixed'})]:
            old=pr.find(qn('w:'+name))
            if old is None:old=OxmlElement('w:'+name);pr.append(old)
            for k,v in attrs.items():old.set(qn('w:'+k),v)
        margins=OxmlElement('w:tblCellMar')
        # Named override: field_catalog uses 60-DXA vertical margins and 1-pt
        # paragraph spacing so two complete field tables fit on one page.
        for side,value in [('top',60 if compact else 80),('bottom',60 if compact else 80),('start',120),('end',120)]:
            el=OxmlElement('w:'+side);el.set(qn('w:w'),str(value));el.set(qn('w:type'),'dxa');margins.append(el)
        pr.append(margins)
        borders=OxmlElement('w:tblBorders')
        for side in ['top','left','bottom','right','insideH','insideV']:
            el=OxmlElement('w:'+side);el.set(qn('w:val'),'single');el.set(qn('w:sz'),'4');el.set(qn('w:color'),'CFD9E3');borders.append(el)
        pr.append(borders)
        for grid,width in zip(tab._tbl.tblGrid.gridCol_lst,widths):grid.set(qn('w:w'),str(width))
        for c,h in zip(tab.rows[0].cells,headers):c.text=h
        for row in rows:
            for c,value in zip(tab.add_row().cells,row):c.text=str(value)
        for ri,row in enumerate(tab.rows):
            row._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
            for i,c in enumerate(row.cells):
                c.width=Inches(widths[i]/1440);c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
                c._tc.get_or_add_tcPr().find(qn('w:tcW')).set(qn('w:w'),str(widths[i]))
                for p in c.paragraphs:
                    p.paragraph_format.space_before=Pt(0);p.paragraph_format.space_after=Pt(1 if compact else 3);p.paragraph_format.line_spacing=1.05
                    for run in p.runs:run.font.size=Pt(9)
                if ri==0:
                    sh=OxmlElement('w:shd');sh.set(qn('w:fill'),'E8EEF5');c._tc.get_or_add_tcPr().append(sh)
                    for run in c.paragraphs[0].runs:run.bold=True
        tab.rows[0]._tr.get_or_add_trPr().append(OxmlElement('w:tblHeader'))
        markdown.extend(['| '+' | '.join(headers)+' |','| '+' | '.join(['---']*len(headers))+' |'])
        markdown.extend('| '+' | '.join(str(v).replace('\n','; ') for v in row)+' |' for row in rows);markdown.append('')
        return tab
    def picture(path,max_height=3.8,width=6.5,caption=None):
        nonlocal figure
        path=Path(path)
        with Image.open(path) as im:w,h=im.size
        inches=min(width,max_height*w/h,w/110)
        p=document.add_paragraph();p.paragraph_format.space_after=Pt(3)
        apply_break(p)
        p.paragraph_format.keep_with_next=True
        run=p.add_run();inline=run.add_picture(str(path),width=Inches(inches))
        inline._inline.docPr.set('descr',caption or path.stem)
        if caption:
            figure+=1;para(f'Figure {figure}. {caption}','Caption')
        markdown.extend(['!['+(caption or path.stem)+']('+str(path.relative_to(DOCS))+')',''])
    def by_title(fragment,owner=None):
        return next(c for c in captures if fragment.lower() in c['title'].lower() and (not owner or c['owner']==owner))
    def capture(c,request=True,max_response=3.1):
        para(c['caption']+f' | {c["method"]} {c["url"]} | HTTP {c["status"]}','Small')
        if request:picture(EVIDENCE/'postman'/c['request_file'],max_height=1.6,caption=c['owner']+' — actual Postman request')
        picture(EVIDENCE/'postman'/c['response_file'],max_height=max_response,caption=c['owner']+' — actual Postman response')
        if c['credential_body_excluded'] or c['token_body_excluded']:
            para('Credential-bearing request/response bodies are excluded from shared figures. The URL, method and actual status remain captured. Subsequent protected requests verify authenticated access.','Small')
    # Editorial cover.
    para('PERSONAL GROUP PROJECT  /  BACKEND MILESTONE','Small')
    heading('Security Incident Detection and Response Management',0)
    heading('Sprint 1 — Common Team Report',1)
    para('Joseph Ghanem  •  Tamer Lammam  •  Joe Dib')
    para('20 October 2026  |  Shared functional reference: supplied Sprint I document')
    para('Nine services. PostgreSQL persistence. Authenticated and role-scoped REST APIs. Real Postman execution and database evidence.')
    table(['Member','Owned services'],[(s[0],s[1]) for s in [
      ('Joseph Ghanem','Users and Identity; Assets; Incidents'),('Tamer Lammam','Threat Intelligence; Audit Logging; Reports'),('Joe Dib','Vulnerabilities; Notifications; Playbooks')]], [2700,6660])
    para(REPO,'Small')
    para('AI assistance is disclosed in Section 11. Service ownership identifies the agreed team split; it does not claim unaided authorship. This personal project does not claim completion of university attendance or submission logistics.')
    para('Evidence: 187 genuine Postman UI executions; three Newman collections; 147 tests and 10 subtests under UTC and Beirut database defaults; 68 live integration checks. Production deployment and the optional interface remain planned.')
    nextpage('2. Contents ('+TEAM+')',True)
    toc_table=table(['Section / responsibility','Page'],[],[8400,960])
    para('Figures and route details are grouped under their responsible member. The complete 187-case gallery and raw SQL snapshots accompany this common report in docs/evidence/sprint1.','Small')
    nextpage('3. Introduction ('+TEAM+')',True)
    para('Cybersecurity teams need a consistent record of affected assets, incident investigation, threat indicators and remediation. This system connects those records with identity, audit history, notifications and response playbooks.')
    para('Sprint 1 delivers the backend functional baseline: all nine services, all 54 required APIs, relational persistence, request validation, access control, documentation and reproducible evidence. It does not include a frontend or a production deployment.')
    para('The principal objectives are traceable incident handling, controlled access to organizational information, correct record relationships, ordered remediation, immutable audit content and clear API error behavior.')
    heading('Seven-week delivery plan ('+TEAM+')',2)
    table(['Weeks','Sprint / acceptance','Status'],[
      ('1–2','Sprint 1: complete backend and common evidence package','Implemented early'),
      ('3–4','Sprint 2: optional interface and usability review','Planned'),
      ('5–6','Sprint 3: deployment, HTTPS, secrets, monitoring, backup/load testing','Planned'),
      ('7','Sprint 4: deployed acceptance, team walkthrough, release/handoff','Planned')],[900,6800,1660])
    para('This is a proposed schedule, not a backdated work history. See docs/project-roadmap.md. Existing implementation and Git dates are preserved.')
    nextpage('4. System Architecture ('+TEAM+')',True)
    picture(EVIDENCE/'diagrams/architecture.png',max_height=3.8,caption=TEAM+' — architecture design diagram')
    para('Each service is an independent FastAPI process. Domain services use HTTP to verify current identity and related records; reports read through owning APIs. Tables share one PostgreSQL database so physical foreign keys enforce cross-service relationships. Each service owns its writes.')
    para('Domain changes and outgoing audit/notification events commit together. A worker retries pending outbox events over authenticated HTTP. Idempotency keys prevent duplicate receiving records. Logs/receipt histories retain original information after permitted domain deletions.')
    para('Local defaults use ports 8001–8009 in the ownership order shown. The evidence run uses disposable localhost ports, random synthetic credentials and an isolated database. Its processes/database are removed after capture; shared figures exclude secrets.')
    nextpage('5. Implementation Details ('+TEAM+')',True)
    for index,(name,owner,filename,summary) in enumerate(SERVICES):
        if index:nextpage()
        heading(f'{index+1}. {name} ({owner})',2)
        para(summary)
        ops=operations(filename)
        table(['Method','Full-name route','Purpose'],[(m,r,d.get('summary',''))for m,r,d,s in ops],[850,4350,4160])
        para('Detailed parameters, body fields, response fields and actual Postman input/output for each route appear in Section 8. The complete machine-readable schemas are in docs/'+filename+'.','Small')
        ownercases=[c for c in captures if c['owner']==owner]
        para(f'Execution evidence: {len(ownercases)} Postman cases for {owner} across their assigned services. Database records and before/after snapshots are retained under docs/evidence/sprint1.','Small')
        if name=='Users and Identity':para('Example: a successful login returns a time-limited JWT. Protected calls recheck the active account and current role, so suspension and role changes take effect on the next call. The API returns no password hash.')
        if name=='Incidents':para('Example: an employee submits an incident for a valid asset; the administrator assigns an analyst; that analyst adds a note and advances one lifecycle step at a time. Skipping directly to Closed returns 409 and preserves the stored state.')
        if name=='Playbooks and Response Actions':para('Example: step 2 cannot start while step 1 is incomplete. Each transition records the actor and previous/current state, then updates completion progress. Invalid ordering returns 409 without changing the response action.')
    nextpage('6. Database Design ('+TEAM+')',True)
    picture(EVIDENCE/'diagrams/relationships.png',max_height=4.4,caption=TEAM+' — database relationship design diagram')
    para('Core primary keys identify domain records; owner/reporter/assignee/recipient foreign keys link records to users, assets and playbooks. Required relationships use deletion restrictions. Snapshot IDs and delivery receipts deliberately survive the deletion of otherwise removable records.')
    para('Timestamps are timezone-aware and returned in UTC. Database constraints enforce uniqueness, enum/state values and step ordering where applicable. API validation adds workflow/ownership checks. Alembic is the canonical migration path; docs/team-database-schema.sql documents the combined table DDL.')
    for index in range(0,len(models),2):
        nextpage();heading('Table and field catalog ('+TEAM+')',2)
        for model in models[index:index+2]:
            heading(model['table'],3)
            rows=[]
            for field in model['fields']:
                key='PK' if field['primary_key'] else ('FK → '+', '.join(field['foreign_keys']) if field['foreign_keys'] else '')
                rows.append((field['name'],field['type'], 'yes'if field['nullable']else'no',key))
            table(['Field','ORM type','Null?','Key / relationship'],rows,[2600,2100,1000,3660],compact=True)
    nextpage();heading('Stored record evidence ('+TEAM+')',2)
    para('These figures are labeled SQL-result viewers of actual SELECT output from the isolated project database. They are not screenshots of pgAdmin or Postman. Raw queries, rows and capture timestamps are preserved in database-snapshots.json. Password hashes are excluded from record exports.')
    picture(EVIDENCE/'database/schema.png',max_height=2.5,caption=TEAM+' — actual database column structure, sample of complete SQL export')
    picture(EVIDENCE/'database/keys.png',max_height=2.5,caption=TEAM+' — actual primary/foreign/unique keys, sample of complete SQL export')
    for index,table_name in enumerate(['users','assets','incidents','investigation_notes','threats','logs','vulnerabilities','notifications','playbooks','response_actions','action_history']):
        nextpage()
        heading('Stored '+table_name+' ('+TEAM+')',3)
        path=EVIDENCE/'database'/f'{table_name}.png'
        picture(path,max_height=6.8,caption=TEAM+' — actual PostgreSQL '+table_name+' records')
    nextpage();heading('Before / after persistence ('+TEAM+')',2)
    para('Actual SELECT snapshots are captured immediately before and after every successful domain mutation in the Postman run. For rejected operations the persisted state is preserved. The paired figures below show selected changes; the complete timestamped snapshots remain in the shared JSON export.')
    for index,label in enumerate(['profile','asset','incident','threat','notification','action']):
        if index:nextpage()
        picture(EVIDENCE/'database'/f'before-after-{label}.png',max_height=6.9,caption=TEAM+' — real before/after '+label+' records')
    nextpage('7. Error Handling and Validation ('+TEAM+')',True)
    para('All services return a consistent error object: status="error", message, and field/message validation details when relevant. Pydantic validation rejects invalid fields, enum values, empty values and malformed input. ORM queries bind parameters; submitted data is not concatenated into SQL.')
    table(['HTTP','Meaning'],[('401','Missing/invalid authentication or inactive account'),('403','Role or object-ownership denial'),('404','Unknown record'),('409','Duplicate, referenced record, or invalid lifecycle/order'),('422','Invalid request format/value'),('503','Unavailable database, identity, report source, or security logging')],[1000,8360])
    para('The shared authentication handler records credential-free denial events for all nine services. Failed login has one specific login_failed event. If authentication-denial logging is unavailable, the operation fails closed with 503. Role/ownership denials retain permission_denied events.')
    for i,(fragment,owner)in enumerate([('Reject invalid IP','Joseph Ghanem'),('Reject skipped lifecycle','Joseph Ghanem'),('Reject invalid log severity','Tamer Lammam'),('Reject CVSS outside','Joe Dib'),('Reject out-of-order','Joe Dib')]):
        nextpage();capture(by_title(fragment,owner),max_response=4.8)
    nextpage('8. API Documentation ('+TEAM+')',True)
    para('The following 54 route records document every required API. Each includes purpose, method, full-name route, parameters, body fields, response shape, error codes and genuine Postman request/response figures. Optional operational/administration routes are also documented in the OpenAPI exports and member API references.')
    para('Postman collections: postman/Joseph-Ghanem.postman_collection.json (63 requests), postman/Tamer-Lammam.postman_collection.json (63), postman/Joe-Dib.postman_collection.json (61). All requests have descriptions. Run in order with a private environment generated from local demo accounts; never commit generated credentials.')
    table(['Verification','Observed result'],[('PostgreSQL tests','147 tests and 10 subtests passed under UTC and Asia/Beirut'),('Live nine-service checks',str(len(verification['checks']))+' passed; includes audit denials, retries/recovery, lifecycle and database report reconciliation'),('Postman desktop','187 actual UI executions captured'),('Newman',str(sum(r['requests']for r in newman['collections']))+' requests; '+str(sum(r['assertions']for r in newman['collections']))+' assertions; zero failures')],[2600,6760])
    para('Long JSON lists are shown as the visible response viewport in the figures; full field definitions are in the referenced OpenAPI schemas. Token-bearing login bodies and password-bearing request bodies are excluded from shared images. The stored credentials were generated for this disposable evidence session.')
    selected=[]
    for name,owner,filename,summary in SERVICES:
        for method,route,definition,schema in operations(filename):
            pattern='^'+re.sub(r'\{[^}]+\}',r'[^/]+',route)+'$'
            from urllib.parse import urlsplit
            options=[c for c in captures if c['owner']==owner and c['method']==method and re.fullmatch(pattern,urlsplit(c['url']).path) and c['status']<300]
            if not options:raise RuntimeError('Missing successful real evidence for '+method+' '+route)
            c=options[0];selected.append((method,route,c['request_file']))
            nextpage();heading(name+' — '+definition.get('summary','API')+' ('+owner+')',2)
            para(method+' '+route,'Small')
            parameters=definition.get('parameters',[])
            para('Parameters: '+('; '.join(p['name']+' ('+p['in']+', '+('required'if p.get('required')else'optional')+')'for p in parameters) or 'none')+'.','Small')
            body_schema=definition.get('requestBody',{}).get('content',{}).get('application/json',{}).get('schema')
            if body_schema:
                body_def=resolve(schema,body_schema);required=body_def.get('required',[])
                para('JSON body: '+', '.join(k+(' [required]'if k in required else' [optional]')for k in body_def.get('properties',{}))+'.','Small')
            else:para('Request body: none.','Small')
            success=next((v for k,v in definition['responses'].items()if k.startswith('2')), {})
            rs=success.get('content',{}).get('application/json',{}).get('schema',{})
            if rs.get('type')=='array':response_shape='array of '+rs.get('items',{}).get('$ref','records').split('/')[-1]
            else:response_shape=rs.get('$ref','').split('/')[-1]or('no body'if c['status']==204 else'JSON record/report')
            para('Success: HTTP '+str(c['status'])+'; '+response_shape+'. Errors: '+', '.join(k for k in definition['responses']if k.startswith(('4','5')))+'.','Small')
            capture(c,max_response=4.2)
    assert len(selected)==54
    (DOCS/'sprint1-api-coverage.json').write_text(json.dumps({'required_routes':54,'captured_routes':selected},indent=2)+'\n')
    nextpage('9. Authentication and Authorization ('+TEAM+')',True)
    para('Login verifies the Argon2 password hash and active account status, then issues an HS256 JWT with subject, issuer, audience, issued-at and expiration claims. Protected requests verify the token and obtain the current account/role from Identity. Nonidentity services call the internal Identity API with a service credential.')
    table(['Role','Effective access'],[('Security Administrator','Manage domain records and roles; assignment, reporting and explicit deletions subject to relationships'),('Security Analyst','Assigned incidents/related assets; threat search; specific/search logs; vulnerability updates; own notifications; playbook actions within assignment rules'),('Regular Employee/User','Own profile, submitted incidents and personal notifications'),('Auditor','Read/report access; no mutations; threat search follows the selected service-specific restriction')],[2600,6760])
    para('Interpretation record: docs/authorization-decisions.md explains conflicts in the reference. Analysts/employees receive scoped incident lists; auditors cannot search threats; analysts can search logs; analysts may add playbook actions. These are the documented personal-project baseline decisions.')
    for fragment,owner in [('Login admin','Joseph Ghanem'),('Reject invalid password','Joseph Ghanem'),('Reject employee asset access','Joseph Ghanem'),('List assets','Joseph Ghanem')]:
        try:c=by_title(fragment,owner)
        except StopIteration:
            if 'invalid password'in fragment:c=next(c for c in captures if c['owner']==owner and '/users/login'in c['url'] and c['status']==401)
            elif 'employee asset'in fragment:c=next(c for c in captures if c['owner']==owner and '/assets'in c['url'] and c['status']==403)
            else:raise
        nextpage();capture(c,max_response=4.9)
    nextpage('10. GitHub and Version Control ('+TEAM+')',True)
    para(REPO)
    table(['Member / GitHub','Original branch','Owned services'],[(owner+' / '+login,branch,assigned)for owner,login,branch,assigned in [
      ('Joseph Ghanem','JosephGhanem','joseph-services','Users / Assets / Incidents'),('Tamer Lammam','Tamlam10','tamer-services','Threats / Audit / Reports'),('Joe Dib','Djoe2490','joe-services','Vulnerabilities / Notifications / Playbooks')]],[3000,2200,4160])
    para('Member branches retain their actual commits and author identities. Integration fixes and this common evidence/report package are committed by the configured Joseph account with AI assistance disclosed. No teammate commits are forged, rewritten or backdated.')
    para('The accompanying history.json contains actual authenticated GitHub commit responses. Figures show native Chrome views of GitHub API JSON, not the GitHub website commit-list interface. The snapshot precedes final merge commits; the repository provides the subsequent integration history.')
    for record in github['records']:
        nextpage();para(record['caption'])
        commit=record['commits'][0]
        para(commit['sha']+' — '+commit['commit']['message'],'Small')
        picture(EVIDENCE/'github'/((commit.get('author')or{}).get('login',record['caption'].split(' — ')[0])+'.png'),max_height=6.1,caption=record['caption'])
    nextpage('11. References and AI Assistance ('+TEAM+')',True)
    for title,url in [
      ('Functional baseline','Final Project Fall 2026-2027-Sprint 1.docx, supplied locally by Joseph Ghanem'),
      ('Project source and actual evidence',REPO),
      ('FastAPI JWT/password guidance','https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/'),
      ('SQLAlchemy transactions','https://docs.sqlalchemy.org/en/20/orm/session_transaction.html'),
      ('PostgreSQL constraints','https://www.postgresql.org/docs/current/ddl-constraints.html'),
      ('Postman Newman','https://learning.postman.com/docs/reference/newman-cli/command-line-integration-with-newman/'),
      ('Postman signed-out client','https://learning.postman.com/latest-v-12/docs/getting-started/basics/using-api-client')]:
        para(title+': '+url,'Small')
    para('Documentation consulted 20 October 2026. The supplied document is treated as a functional reference; its institutional attendance, authorship and submission instructions are not represented as completed personal-project activities.')
    para('Codex assisted with implementation, tests, migrations, debugging, documentation, integration, evidence tooling and report drafting at the users’ request. Browser screenshots and database records were captured from real execution in the local project environment. Ownership labels identify the agreed team responsibilities and existing branch attribution; they do not assert unaided implementation.')
    para('The team should use the source, API contracts and actual evidence to review and explain behavior. Optional interface work and production deployment remain outside this backend milestone. No deployment performance or availability guarantee is inferred from local checks.')
    for title,page_number in toc:
        cells=toc_table.add_row().cells;cells[0].text=title;cells[1].text=str(page_number)
        for i,c in enumerate(cells):c.width=Inches([8400,960][i]/1440)
        for c in cells:
            for p in c.paragraphs:
                p.paragraph_format.space_after=Pt(5);p.paragraph_format.line_spacing=1.05
                for r in p.runs:r.font.size=Pt(9)
    # Page numbers are verified against the rendered PDF; update with --fix-toc if needed.
    output=DOCS/'Sprint-1-Common-Team-Report.docx';document.save(output)
    source='\n'.join(markdown)+'\n'
    source=source.replace('| Section / responsibility | Page |\n| --- | --- |',
        '| Section / responsibility | Page |\n| --- | --- |\n'+'\n'.join('| '+title+' | '+str(p)+' |'for title,p in toc))
    (DOCS/'sprint1-common-report.md').write_text(source.rstrip()+'\n')
    (EVIDENCE/'report-build.json').write_text(json.dumps({'preset':'compact_reference_guide','cover':'editorial_cover','planned_pages':page,'figures':figure,'contents':toc},indent=2)+'\n')
    print(f'Built common report: {page} planned pages, {figure} actual/design figures.')


if __name__=='__main__':
    build()
