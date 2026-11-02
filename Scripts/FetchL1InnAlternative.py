"""Fetch only selected CC0 files from Quaternius's official public download folder."""
import hashlib
import json
import subprocess
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'SourceArt/Quaternius/MedievalVillage';OUT.mkdir(parents=True,exist_ok=True)
files={'Inn.fbx':'1xvTGMIJ8tRqbuuZo5igMoUt0egER_4GI','House_1.fbx':'1CznBFGM58ugGFg5b4u8N4ZSyfzjevXkb','License.txt':'1LR9tv4lpj1lS5ndYkWMWxZLHaAKjCNDk'}
records=[]
for name,file_id in files.items():
    path=OUT/name
    if not path.exists():
        url='https://drive.usercontent.google.com/download?id='+file_id+'&export=download&authuser=0&confirm=t'
        result=subprocess.run(['C:/Windows/System32/curl.exe','--fail','--location','--silent','--show-error','--max-time','90',url],capture_output=True,check=True)
        data=result.stdout
        if name.endswith('.fbx'):assert data.startswith(b'Kaydara FBX Binary'),(name,data[:100])
        else:assert b'CC0' in data or b'public domain' in data.lower(),data[:200]
        path.write_bytes(data)
    records.append(dict(file=name,drive_id=file_id,bytes=path.stat().st_size,sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
(OUT/'source.json').write_text(json.dumps(dict(creator='Quaternius',title='Medieval Village Pack',official_page='https://quaternius.com/packs/medievalvillage.html',official_folder='https://drive.google.com/drive/folders/18T92VcNldHG0ugWo1u0hSJGDLua-n7o5',license='CC0',files=records),indent=2),encoding='utf-8')
print(json.dumps(records))
