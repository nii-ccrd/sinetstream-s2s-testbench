"""Validate a competition checkout without access to the private S2S/S4S cores."""
import argparse
import json
from pathlib import Path
from sport_archive import check, digest, read_zip, sport_files

p=argparse.ArgumentParser()
p.add_argument("checkout",type=Path)
p.add_argument("repo")
p.add_argument("version")
p.add_argument("output",type=Path)
args=p.parse_args()
raw=sport_files(args.checkout,args.repo,args.version)
check(raw==sport_files(args.checkout,args.repo,args.version),"archive must be reproducible")
files=read_zip(raw)
manifest=json.loads(files["sport.json"])
for profile in manifest["profiles"]:
    prefix="s4s/"+profile.split("/",1)[1]+"/"
    definition=json.loads(files[prefix+"profile.json"])
    for msg in definition["messages"]:
        schema=json.loads(files[prefix+msg["type"]+".schema.json"])
        check("$id" in schema and "$schema" in schema,"missing published schema ID")
        samples=[json.loads(b) for k,b in files.items() if k.startswith(prefix+"examples/") and "/invalid/" not in k]
        check(any(s["topic"].split("/")[2:5]==profile.split("/") and s["topic"].endswith("/"+msg["type"]) and s["payload"] for s in samples),"missing matching MQTT sample")
for kind,name in (("publishers","module.json"),("subscribers","subscriber.json")):
    for key in manifest[kind]:
        binding=json.loads(files["s2s/"+kind+"/"+key+"/"+name])
        check(isinstance(binding,dict),"invalid S2S binding")
args.output.write_bytes(raw)
print(digest(raw),args.output.name)

