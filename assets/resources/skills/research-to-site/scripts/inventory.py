"""只读目录盘点；默认排除useless及常见凭据，精确例外不会恢复整个目录。"""
from pathlib import Path
import argparse,json,os,re,stat,subprocess,sys

def inventory(root,tags=('useless',),allow_files=(),omit=()):
    base=Path(root).resolve();entries=[];excluded=[];seen=set();omitted={str(Path(p).resolve()) for p in omit}
    if not base.is_dir():raise ValueError('Source directory does not exist')
    sensitive=lambda name:bool(re.match(r'^(?:\.env(?:\..*)?|id_(?:rsa|ed25519|ecdsa)(?:\.pub)?|credentials|gittoken|.*\.pem)$',name,re.I))
    def add(path,exception=False):
        relative=path.relative_to(base).as_posix()
        if relative in seen or str(path.resolve()) in omitted:return
        info=path.lstat();kind='symlink' if stat.S_ISLNK(info.st_mode) else 'directory' if stat.S_ISDIR(info.st_mode) else 'file'
        entries.append(dict(path=relative,kind=kind,bytes=info.st_size,exception=exception));seen.add(relative)
    for directory,dirs,files in os.walk(base,followlinks=False):
        excluded.extend((Path(directory)/d).relative_to(base).as_posix()+'/' for d in dirs if any(t.lower() in d.lower() for t in tags))
        dirs[:]=sorted(d for d in dirs if d not in {'.git','__pycache__'} and not any(t.lower() in d.lower() for t in tags))
        for name in sorted(dirs+files):
            path=Path(directory)/name
            if sensitive(name) or any(t.lower() in name.lower() for t in tags):excluded.append(path.relative_to(base).as_posix());continue
            add(path)
    for relative in allow_files:
        path=base/relative;resolved=path.resolve()
        try:resolved.relative_to(base)
        except ValueError:raise ValueError('Exact-file exception is outside root') from None
        if not path.is_file() or path.is_symlink() or sensitive(path.name):raise ValueError('Invalid exact-file exception')
        add(path,True)
    entries.sort(key=lambda x:x['path']);return {'entries':entries,'excluded':excluded,'file_count':sum(x['kind']=='file' for x in entries),'logical_bytes':sum(x['bytes'] for x in entries if x['kind']=='file')}

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--root',required=True);parser.add_argument('--output',type=Path,required=True);parser.add_argument('--ssh',help='Existing SSH alias; no remote software is installed');parser.add_argument('--exclude-tag',action='append');parser.add_argument('--allow-file',action='append',default=[]);args=parser.parse_args();tags=args.exclude_tag if args.exclude_tag is not None else ['useless']
    if args.ssh:
        if not re.fullmatch(r'[A-Za-z0-9_][A-Za-z0-9_.@-]*',args.ssh):raise ValueError('Use an existing SSH alias')
        source=Path(__file__).read_text(encoding='utf-8').split('def main():',1)[0];config=json.dumps(dict(root=args.root,tags=tags,allow_files=args.allow_file));payload=source+'\nconfig=json.loads('+repr(config)+')\nprint(json.dumps(inventory(**config),ensure_ascii=False))\n'
        result=subprocess.run(['ssh','-o','BatchMode=yes','-o','ConnectTimeout=10','-o','StrictHostKeyChecking=yes',args.ssh,'python3 -'],input=payload.encode('utf-8'),capture_output=True)
        if result.returncode:raise RuntimeError(result.stderr.decode('utf-8',errors='replace'))
        data=json.loads(result.stdout)
    else:data=inventory(args.root,tags,args.allow_file,[args.output])
    args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({k:data[k] for k in ['file_count','logical_bytes']}))

if __name__=='__main__':main()
