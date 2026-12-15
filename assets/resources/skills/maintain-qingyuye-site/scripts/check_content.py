#!/usr/bin/env python3
"""只读检查Jekyll内容结构；依赖PyYAML，不执行发布、分析或环境安装。"""
from pathlib import Path
from html.parser import HTMLParser
import argparse,collections,json,re,sys
import yaml

class Markup(HTMLParser):
    def __init__(self):super().__init__();self.ids=[];self.tabs=[];self.panels={};self.function_ids=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if a.get('id'):self.ids.append(a['id'])
        if a.get('role')=='tab':self.tabs.append(a)
        if a.get('role')=='tabpanel' and a.get('id'):self.panels[a['id']]=a
        if tag=='details' and 'data-function-item' in a:self.function_ids.append(a.get('id'))

def frontmatter(text):
    match=re.match(r'\A---\r?\n(.*?)\r?\n---(?:\r?\n|$)',text,re.S)
    if not match:return {}
    value=yaml.safe_load(match.group(1))
    if not isinstance(value,dict):raise ValueError('frontmatter must be a mapping')
    return value

def check(root,paths,complete=False):
    errors=[];warnings=[];routes={};count=0
    def fail(path,message):errors.append(str(path)+': '+message)
    for path in paths:
        rel=path.relative_to(root).as_posix();count+=1
        try:
            if path.suffix not in ['.md','.txt','.html','.yml','.yaml','.json']:continue
            text=path.read_text(encoding='utf-8-sig')
            if re.search(r'-----BEGIN [A-Z ]*PRIVATE KEY-----|github_pat_[A-Za-z0-9_]{20,}|ghp_[A-Za-z0-9]{30,}',text):fail(rel,'credential signature found')
            if path.suffix in ['.yml','.yaml']:
                data=yaml.safe_load(text)
                if rel.endswith('_data/resource_sections.yml'):
                    ids=[x['id'] for x in data];urls=[x['url'] for x in data]
                    if len(ids)!=len(set(ids)) or len(urls)!=len(set(urls)):fail(rel,'duplicate resource id or URL')
                if rel.endswith('_data/skill_files.yml'):
                    for owner,items in data.items():
                        for item in items:
                            if not item['url'].startswith('/assets/resources/skills/'+owner+'/'):fail(rel,'file assigned to the wrong Skill: '+item['path'])
                            if '..' in Path(item['path']).parts:fail(rel,'Skill path leaves its folder')
                            if not item.get('note'):fail(rel,'Skill file has no purpose annotation')
                            if complete and not (root/item['url'].lstrip('/')).is_file():
                                routes_file=root/(item['url'].lstrip('/')+'.txt')
                                if not routes_file.is_file() or frontmatter(routes_file.read_text(encoding='utf-8')).get('permalink')!=item['url']:fail(rel,'missing Skill download: '+item['url'])
            if path.suffix in ['.md','.txt','.html']:
                fm=frontmatter(text)
                if 'permalink' in fm:
                    route=fm['permalink']
                    if route in routes:fail(rel,'duplicate permalink also used by '+routes[route])
                    routes[route]=rel
                for key in ['published','hide_sidebar','resource_index','tools_index']:
                    if key in fm and not isinstance(fm[key],bool):fail(rel,key+' must be a YAML boolean')
                if rel.startswith('_posts/'):
                    if not re.match(r'_posts/\d{4}-\d{2}-\d{2}-.+\.md$',rel):fail(rel,'post filename must start with YYYY-MM-DD-')
                    if not fm.get('title'):fail(rel,'post title missing')
                    if 'date' in fm and str(fm['date'])[:10]!=Path(rel).name[:10]:warnings.append(rel+': frontmatter date overrides the filename date; confirm intended publication date')
                    if 'tags' in fm and not isinstance(fm['tags'],list):fail(rel,'tags must be a list')
                if path.suffix=='.html':
                    markup=Markup();markup.feed(text);duplicates=[key for key,value in collections.Counter(markup.ids).items() if value>1]
                    if duplicates:fail(rel,'duplicate HTML IDs: '+', '.join(duplicates))
                    for tab in markup.tabs:
                        target=tab.get('data-tab-target');panel=markup.panels.get(target,{})
                        if not target or tab.get('aria-controls')!=target or panel.get('aria-labelledby')!=tab.get('id'):fail(rel,'tab/panel target or aria link mismatch: '+str(tab.get('id')))
                    if any(not item for item in markup.function_ids):fail(rel,'function details requires a stable ID')
                if complete:
                    rendered=re.sub(r'{%-?\s*raw\s*-?%}.*?{%-?\s*endraw\s*-?%}','',text,flags=re.S)
                    for target in re.findall(r'{%-?\s*include\s+([A-Za-z0-9_./-]+)',rendered):
                        if not (root/'_includes'/target).is_file():fail(rel,'unresolved static Liquid include: '+target)
        except (ValueError,KeyError,TypeError,yaml.YAMLError,UnicodeError) as error:fail(rel,str(error))
    return {'checked_files':count,'routes':len(routes),'warnings':warnings,'errors':errors}

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--root',type=Path,required=True);parser.add_argument('--paths',nargs='+');parser.add_argument('--complete-site',action='store_true');args=parser.parse_args();root=args.root.resolve()
    paths=[root/p for p in args.paths] if args.paths else [p for p in root.rglob('*') if p.is_file() and not any(part in ['.git','node_modules','.venv','__pycache__'] for part in p.relative_to(root).parts)]
    for p in paths:
        if not p.resolve().is_relative_to(root) or not p.is_file():parser.error('Path missing or outside root')
    result=check(root,paths,args.complete_site);print(json.dumps(result,ensure_ascii=False,indent=2));return bool(result['errors'])

if __name__=='__main__':sys.exit(main())
