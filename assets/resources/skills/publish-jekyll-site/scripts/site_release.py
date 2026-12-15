"""GitHub Pages精确计划与原子提交；需要当前任务已授权发布，凭据不进入计划。"""
from pathlib import Path,PurePosixPath
import argparse,base64,hashlib,io,json,os,re,sys,time,urllib.request,urllib.error,urllib.parse,zipfile

def blob_sha(data):return hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
def save(path,data):Path(path).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
def token_value():
    value=os.environ.get('GITHUB_TOKEN') or os.environ.get('GITHUB_PAT')
    if not value:raise ValueError('Current environment has no GitHub authentication; use the task-authorized local adapter or host login')
    return value

class GitHub:
    def __init__(self,repository,token):
        if not re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+',repository):raise ValueError('Invalid owner/repository')
        self.base='https://api.github.com/repos/'+repository;self.headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28','User-Agent':'research-to-site-release'}
    def request(self,path,method='GET',body=None):
        data=None if body is None else json.dumps(body,ensure_ascii=False).encode('utf-8');headers=dict(self.headers)
        if data is not None:headers['Content-Type']='application/json'
        attempts=3 if method=='GET' else 1
        for attempt in range(attempts):
            try:
                with urllib.request.urlopen(urllib.request.Request(self.base+path,data=data,headers=headers,method=method),timeout=60) as response:return json.load(response)
            except urllib.error.HTTPError as error:
                if method=='GET' and error.code>=500 and attempt+1<attempts:time.sleep(attempt+1);continue
                raise RuntimeError('GitHub API returned status '+str(error.code)) from None
            except (urllib.error.URLError,TimeoutError):
                if attempt+1==attempts:raise RuntimeError('GitHub request did not complete; inspect remote state before retrying') from None
                time.sleep(attempt+1)
    def head(self,branch):return self.request('/git/ref/heads/'+urllib.parse.quote(branch,safe=''))['object']['sha']
    def tree(self,commit):
        tree=self.request('/git/commits/'+commit)['tree']['sha'];result=self.request('/git/trees/'+tree+'?recursive=1')
        if result.get('truncated'):raise ValueError('Remote tree truncated; narrow the workflow before publishing')
        return tree,{x['path']:x['sha'] for x in result['tree'] if x['type']=='blob'}

def inspect_payload(name,data,depth=0):
    parts=PurePosixPath(name).parts
    if any(part.lower() in ('.git','.env') for part in parts) or name.lower().endswith(('.dpapi','.sqlite3')):raise ValueError('Private state file in release')
    if re.search(rb'-----BEGIN [A-Z ]*PRIVATE KEY-----|github_pat_[A-Za-z0-9_]{20,}|ghp_[A-Za-z0-9]{30,}',data):raise ValueError('Credential signature found in a staged payload')
    if name.lower().endswith('.zip'):
        if depth>=3:raise ValueError('Nested archive requires separate review')
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            items=archive.infolist()
            if len(items)>10000 or sum(item.file_size for item in items)>256*1024*1024:raise ValueError('Archive review limit exceeded')
            for item in items:
                path=PurePosixPath(item.filename)
                if path.is_absolute() or '..' in path.parts or ':' in item.filename or chr(92) in item.filename or (item.external_attr>>16)&0o170000==0o120000:raise ValueError('Unsafe archive member path')
                if not item.is_dir():inspect_payload(item.filename,archive.read(item),depth+1)

def stage_files(stage,paths):
    root=Path(stage).resolve();files={}
    for name in paths:
        if not isinstance(name,str) or not name or ':' in name or '\x00' in name:raise ValueError('Invalid repository path')
        rel=PurePosixPath(name)
        if rel.is_absolute() or '..' in rel.parts or '.git' in rel.parts or '\\' in name:raise ValueError('Invalid repository path')
        file=root.joinpath(*rel.parts)
        if not file.resolve().is_relative_to(root) or not file.is_file() or file.is_symlink():raise ValueError('Stage file is missing or outside stage')
        if file.stat().st_size>100*1024*1024:raise ValueError('File exceeds GitHub ordinary-file limit; choose external hosting')
        data=file.read_bytes()
        inspect_payload(name,data)
        files[name]=data
    if len(files)!=len(paths):raise ValueError('Duplicate staged path')
    return files

def make_plan(spec,base_dir,api):
    stage=(Path(base_dir)/spec['stage']).resolve();files=stage_files(stage,spec['files']);head=api.head(spec['branch']);tree,remote=api.tree(head);hashes={p:blob_sha(b) for p,b in files.items()}
    if spec.get('expected_base_commit') and head!=spec['expected_base_commit']:raise ValueError('Remote baseline changed; refresh shared files before planning')
    return {'repository':spec['repository'],'branch':spec['branch'],'stage':str(stage),'message':spec['message'],'base_commit':head,'base_tree':tree,'before':{p:remote.get(p) for p in files},'files':hashes,'changed_paths':[p for p in files if hashes[p]!=remote.get(p)]}

def apply_plan(plan,api,output):
    files=stage_files(plan['stage'],list(plan['files']));hashes={p:blob_sha(b) for p,b in files.items()}
    if hashes!=plan['files']:raise ValueError('Staged content changed; create a new plan')
    if api.head(plan['branch'])!=plan['base_commit']:raise ValueError('Remote branch changed; compare and create a new plan')
    tree,remote=api.tree(plan['base_commit'])
    if tree!=plan['base_tree'] or any(remote.get(p)!=sha for p,sha in plan['before'].items()):raise ValueError('Remote baseline mismatch')
    if not plan['changed_paths']:
        result={'repository':plan['repository'],'branch':plan['branch'],'commit':plan['base_commit'],'changed_files':0,'files':hashes};save(output,result);return result
    entries=[]
    for i,path in enumerate(plan['changed_paths'],1):
        result=api.request('/git/blobs','POST',{'content':base64.b64encode(files[path]).decode('ascii'),'encoding':'base64'})
        if result['sha']!=hashes[path]:raise ValueError('Uploaded blob hash mismatch')
        entries.append({'path':path,'mode':'100644','type':'blob','sha':result['sha']})
        if i%5==0 or i==len(plan['changed_paths']):print('Uploaded blobs:',i,'/',len(plan['changed_paths']),flush=True)
    new_tree=api.request('/git/trees','POST',{'base_tree':tree,'tree':entries})['sha'];commit=api.request('/git/commits','POST',{'message':plan['message'],'tree':new_tree,'parents':[plan['base_commit']]})
    save(str(output)+'.pending.json',{'repository':plan['repository'],'branch':plan['branch'],'base_commit':plan['base_commit'],'candidate_commit':commit['sha']})
    if api.head(plan['branch'])!=plan['base_commit']:raise ValueError('Remote branch changed; commit created but branch was not advanced')
    try:api.request('/git/refs/heads/'+urllib.parse.quote(plan['branch'],safe=''),'PATCH',{'sha':commit['sha'],'force':False})
    except RuntimeError:
        if api.head(plan['branch'])!=commit['sha']:raise
    if api.head(plan['branch'])!=commit['sha']:raise ValueError('Branch update not confirmed')
    _,final=api.tree(commit['sha'])
    if any(final.get(p)!=sha for p,sha in hashes.items()):raise ValueError('Remote content verification failed')
    result={'repository':plan['repository'],'branch':plan['branch'],'commit':commit['sha'],'commit_url':commit['html_url'],'changed_files':len(entries),'files':hashes};save(output,result);return result

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('mode',choices=['plan','apply','status']);parser.add_argument('input',type=Path);parser.add_argument('--output',type=Path);args=parser.parse_args();data=json.loads(args.input.read_text(encoding='utf-8'));api=GitHub(data['repository'],token_value())
    if args.mode=='status':
        runs=api.request('/actions/runs?branch='+urllib.parse.quote(data['branch'],safe='')+'&per_page=20')['workflow_runs'];result=[{k:r.get(k) for k in ['id','status','conclusion','html_url']} for r in runs if r['head_sha']==data['commit']]
        if args.output:save(args.output,result)
    elif args.mode=='plan':
        if args.output is None:raise ValueError('Use --output to save the reviewable plan')
        result=make_plan(data,args.input.parent,api);save(args.output,result)
    else:
        if args.output is None:raise ValueError('Use --output to save the publication result')
        result=apply_plan(data,api,args.output)
    print(json.dumps(result if args.mode=='status' else {k:v for k,v in result.items() if k not in ['files','before']},ensure_ascii=False,indent=2))

if __name__=='__main__':
    try:main()
    except Exception as error:print(type(error).__name__+': '+str(error),file=sys.stderr);sys.exit(1)
