"""Small, editable examples of production data flows. All inputs are synthetic."""
import csv
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from hashlib import sha256
from pathlib import Path
import sqlite3
from xml.etree import ElementTree as ET


def programs():
    required = {"R7", "C3", "D2"}
    revisions = [(1, {"R7"}), (3, {"R7", "C3"}), (2, {"R7", "D2"})]
    version, covered = max(revisions, key=lambda r: r[0])
    return {"program": "DEMO-OPTICAL", "latest_revision": version, "missing": sorted(required-covered)}


def transfer(out):
    source = out / "lot-a.xml"
    source.write_text('<lot name="DEMO-LOT"><pass serial="DEMO-A" result="pass"/></lot>')
    archive = out / "received"
    archive.mkdir(exist_ok=True)
    def deliver(payload):
        digest = sha256(payload).hexdigest()
        target = archive / (digest + ".xml")
        try:
            with target.open("xb") as f:
                f.write(payload)
        except FileExistsError:
            if target.read_bytes() != payload:
                raise ValueError("Content conflict")
            return "duplicate"
        return "stored"
    states=[deliver(source.read_bytes()),deliver(source.read_bytes())]
    return {"lot": ET.parse(source).getroot().attrib["name"], "delivery": states, "archived":len(list(archive.glob("*.xml")))}


def circuit():
    payload = "DEMO-A,R7,15.2\nDEMO-A,C3,8.1\nDEMO-B,R7,14.8"
    readings = [(s,c,float(v)) for s,c,v in csv.reader(payload.splitlines())]
    return {"boards":len({s for s,_,_ in readings}),"readings":len(readings),
            "out_of_range":[c for _,c,v in readings if c=="R7" and not 14.9<=v<=15.3]}


def attendance():
    events=[("demo-1","2026-01-10T23:00","in"),("demo-1","2026-01-11T07:00","out"),
            ("demo-1","2026-01-11T07:00","out")]
    unique = sorted(set(events))
    start, end = [datetime.fromisoformat(e[1]) for e in unique]
    return {"shift_start_day":start.date().isoformat(),"hours":(end-start).total_seconds()/3600,
            "duplicate_punches":len(events)-len(unique)}


def gate():
    history=[("DEMO-A",2,"FAIL"),("DEMO-B",1,"PASS"),("DEMO-A",1,"PASS")]
    latest={}
    for serial,attempt,result in history:
        if serial not in latest or attempt>latest[serial][0]:
            latest[serial]=(attempt,result)
    return {serial:("release" if result=="PASS" else "hold") for serial,(_,result) in sorted(latest.items())}


def panel():
    xml='<panel><run id="1"><unit id="a" ok="1"/><unit id="b" ok="0"/></run><run id="2"><unit id="b" ok="1"/></run></panel>'
    history=defaultdict(list)
    for run in ET.fromstring(xml):
        for child in run:
            history[child.get("id")].append({"pass":int(run.get("id")),"ok":child.get("ok")=="1"})
    return dict(history)


def solder(out):
    variants=['<inspection><joint ref="U7" pin="1" void="4.25"/></inspection>',
              '<inspection><component name="U8"><pad n="2"><void_percent>2.7</void_percent></pad></component></inspection>']
    rows=[]
    for xml in variants:
        root=ET.fromstring(xml)
        for joint in root.findall("joint"):
            rows.append((joint.get("ref"),joint.get("pin"),float(joint.get("void"))))
        for part in root.findall("component"):
            for pad in part.findall("pad"):
                rows.append((part.get("name"),pad.get("n"),float(pad.findtext("void_percent"))))
    with (out/"joints.csv").open("w",newline="",encoding="utf-8") as f:
        writer=csv.writer(f)
        writer.writerow(["component","pin","void_percent"])
        writer.writerows(rows)
    return {"measurements":rows,"csv":"joints.csv"}


def wip(out):
    events=[("2026-01-02","XRAY","A"),("2026-01-02","XRAY","A"),("2026-01-02","XRAY","B"),
            ("2026-01-02","XRAY REPAIR","C"),("2026-01-01","XRAY","D")]
    by_day=defaultdict(set)
    for day,step,serial in events:
        if step=="XRAY":
            by_day[day].add(serial)
    counts={day:len(serials) for day,serials in sorted(by_day.items())}
    with (out/"work-in-process.csv").open("w",newline="") as f:
        writer=csv.writer(f)
        writer.writerow(["day","exact_step","distinct_boards"])
        writer.writerows((day,"XRAY",n) for day,n in counts.items())
    return counts


def juno(question):
    procedures={"reset fixture":{"area":"test engineering","terms":{"fixture","reset","reiniciar","equipo"}},
                "request supplies":{"area":"materials","terms":{"supplies","pedir","material","stock"}}}
    words=set(question.casefold().strip("?!¿¡.").split())
    matches=[(len(words & p["terms"]),label,p["area"]) for label,p in procedures.items()]
    score,label,area=max(matches)
    return {"procedure":label,"route_to":area} if score else {"route_to":"triage","reason":"no matching procedure"}


def capture(out):
    from PIL import Image, ImageDraw
    image=Image.new("RGB",(160,80),"#eff4ed")
    ImageDraw.Draw(image).rectangle((25,18,65,48),outline="#284f48",width=3)
    backlog=out/"pending"
    backlog.mkdir(exist_ok=True)
    staged=backlog/"demo.png"
    image.save(staged)
    retained=staged.exists()
    received=out/"capture.png"
    received.write_bytes(staged.read_bytes())
    confirmed=sha256(staged.read_bytes()).digest()==sha256(received.read_bytes()).digest()
    if confirmed:
        staged.unlink()
    return {"offline_queue_retained":retained,"confirmed":confirmed,"pending_after_ack":len(list(backlog.iterdir())),"image":"capture.png"}
