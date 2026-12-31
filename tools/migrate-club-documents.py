#!/usr/bin/env python3
"""Migrate the eight full documents from the historical public club pages.
The archived first table contains the document body; other tables, boxes and
images cover legacy site navigation and branding. No content is paraphrased.
"""
from pathlib import Path
from lxml import html, etree
import hashlib, re, json, sys
from html import escape
root=Path(__file__).resolve().parents[1]
source=Path(sys.argv[1]).resolve();out=root/'docs'/'documents';out.mkdir(exist_ok=True)
records=[('Page1046.htm','statuts-2013.html','Statuts du club'),('Page991.htm','reglement-interieur-2013.html','Règlement intérieur'),('Page719.htm','ag-2025.html','Assemblée générale du 25 septembre 2025'),('Page1099.htm','ag-2023.html','Assemblée générale du 5 octobre 2023'),('Page1020.htm','ag-2022.html','Assemblée générale du 27 septembre 2022'),('Page1154.htm','ag-2021.html','Assemblée générale du 30 septembre 2021'),('Page1152.htm','ag-2020.html','Assemblée générale de novembre 2020'),('Page1141.htm','ag-2019.html','Assemblée générale du 17 septembre 2019')]
def norm(s):return ' '.join(s.split())
manifest=[]
for src,name,title in records:
 raw=(source/src).read_bytes();doc=html.fromstring(raw,parser=html.HTMLParser(encoding='cp1252'));tables=doc.xpath('//body//table');assert len(tables)==2
 body=tables[0].xpath('./tr/td/div') or tables[0].xpath('.//td/div');assert len(body)==1;body=body[0]
 original_text=body.text_content()
 # The old source uses Word/Publisher markup. Preserve all textual descendants
 # and paragraphs, line breaks and superscripts; strip VML/absolute decoration.
 for el in body.iter():
  if not isinstance(el.tag,str):continue
  assert el.tag in {'div','p','span','br','sup','b','strong','i','em','u','sub'},(src,el.tag)
  style=el.attrib.get('style','').lower();keep=[]
  if re.search(r'font-weight\s*:\s*(bold|[6-9]00)',style):keep.append('font-weight:bold')
  if re.search(r'font-style\s*:\s*italic',style):keep.append('font-style:italic')
  if re.search(r'text-decoration\s*:\s*underline',style):keep.append('text-decoration:underline')
  if el.tag=='p':
   m=re.search(r'text-align\s*:\s*(center|right|left)',style)
   if m:keep.append('text-align:'+m.group(1))
  el.attrib.clear()
  if keep:el.set('style',';'.join(keep))
 content=''.join(etree.tostring(child,encoding='unicode',method='html',with_tail=True) for child in body)
 archived=html.fromstring('<div>'+escape(body.text or '')+content+'</div>')
 assert archived.text_content()==original_text,src
 url='http://www.bridge-club-cabries-calas.fr/index_fichiers/'+src
 rendered='<!doctype html>\n<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex,nofollow"><meta name="referrer" content="no-referrer"><meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'self\' \'unsafe-inline\'; img-src \'self\'; base-uri \'none\'; form-action \'none\'"><title>'+escape(title)+' · Bridge Club de Cabriès-Calas</title><link rel="stylesheet" href="./archive.css"></head><body><header><a href="../#club">Retour aux documents du club</a><p>Bridge Club de Cabriès-Calas</p><h1>'+escape(title)+'</h1><p class="source">Copie intégrale du document publié sur l’ancien site. Texte original, mise en page adaptée.</p></header><main><article aria-label="Document original" id="document-original">'+escape(body.text or '')+content+'</article></main><footer><p>Source : <a href="'+url+'" target="_blank" rel="noopener noreferrer">ancien site du club</a>.</p><a href="../#club">Retour aux documents du club</a></footer></body></html>'
 p=out/name;p.write_text(rendered,encoding='utf-8');parsed=html.fromstring(p.read_bytes(),parser=html.HTMLParser(encoding='utf-8'));modern=parsed.xpath('//*[@id="document-original"]')[0];assert modern.text_content()==original_text;assert len(modern.xpath('.//p'))==len(body.xpath('.//p'))
 assert not modern.xpath('.//a|.//img|.//script|.//iframe|.//object');manifest.append({'source':url,'file':name,'sha256_original':hashlib.sha256(raw).hexdigest(),'sha256_text':hashlib.sha256(original_text.encode()).hexdigest(),'paragraphs':len(modern.xpath('.//p')),'characters':len(original_text)})
 print(name,len(original_text),'caractères',len(modern.xpath('.//p')),'paragraphes, texte strictement identique')
(root/'tools'/'documents-manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
