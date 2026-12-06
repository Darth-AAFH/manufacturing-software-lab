"""Run a synthetic portfolio example, saving any generated artifacts in its own folder."""
import argparse
from contextlib import closing
from html import escape
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from examples import operations as ops, inspection as view
import lab


def report(db,out,serial):
    rows=view.findings(db,out,serial)
    content="\n".join(f'<figure><img src="{escape(row["image"])}" alt="Inspection"><figcaption>Pass {row["attempt"]}, {row["side"]}, {row["component"]}</figcaption></figure>' for row in rows)
    (out/"report.html").write_text('<!doctype html><meta charset="utf-8"><title>Inspection report</title><h1>'+escape(serial)+'</h1>'+content,encoding="utf-8")
    return {"serial":serial,"observations":len(rows),"report":"report.html"}


def chip(db,out,question):
    q=question.casefold()
    if "ticket" in q:
        status="assigned" if "asign" in q else ("open" if "abiert" in q else None)
        rows=lab.tickets(db,status)
        target="tickets.json"
        result={"count":len(rows),"status":status,"tickets":[r["ticket"] for r in rows]}
    elif "falso" in q or "calidad" in q:
        rows=lab.quality(db)
        result={"false_calls":rows["false_calls"],"confirmed_defects":rows["confirmed_defects"]}
        target="quality.json"
    else:
        return {"supported":["tickets asignados","tickets abiertos","cuántos falsos"],"match":False}
    (out/target).write_text(json.dumps(rows,indent=2),encoding="utf-8")
    return dict(result,source=target)


def incident(db):
    # Ticket 1001 is already assigned. Its identity survives reassignment and closure.
    db.executemany("INSERT INTO ticket_events VALUES (?,?,?,?)",[
        (1001,3,"assigned","Transferred to demo support B"),(1001,4,"closed","Resolution confirmed")])
    events=db.execute("SELECT step,status,message FROM ticket_events WHERE ticket=1001 ORDER BY step")
    return {"ticket":1001,"timeline":[dict(r) for r in events],"current":lab.tickets(db,"closed")}


def run(name,out,serial="DEMO-BOARD-01",side="TOP",component="R7",attempt=2,question="tickets asignados"):
    out.mkdir(parents=True,exist_ok=True)
    with closing(lab.database()) as db:
        actions={
            "programs":ops.programs,"transfer":lambda:ops.transfer(out),"ict":ops.circuit,
            "visorone":lambda:view.findings(db,out,serial),"cad":lambda:view.cad(out,side),
            "finding":lambda:exact(db,out,serial,attempt,side,component),
            "depth":lambda:view.depth(out),"capture":lambda:ops.capture(out),"mosaic":lambda:view.mosaic(out),
            "metrics":lambda:lab.quality(db),"chip":lambda:chip(db,out,question),"gate":ops.gate,
            "tickets":lambda:incident(db),"attendance":ops.attendance,"xray":lambda:view.region(out,component),
            "report":lambda:report(db,out,serial),"solder":lambda:ops.solder(out),
            "matrix":lambda:view.data_matrix(out,serial),"wip":lambda:ops.wip(out),
            "juno":lambda:ops.juno(question),"panel":ops.panel,"segment":lambda:view.segment(out)}
        return actions[name]()


def exact(db,out,serial,attempt,side,component):
    row=lab.evidence(db,serial,attempt,side,component)
    if row is None:
        return {"found":False}
    image=row["evidence"]+".png"
    view.draw_board(attempt,side).save(out/image)
    return dict(row,image=image,found=True)


NAMES="programs transfer ict visorone cad finding depth capture mosaic metrics chip gate tickets attendance xray report solder matrix wip juno panel segment".split()
if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name",choices=NAMES+["all"])
    parser.add_argument("--out",type=Path,default=Path("demo-output"))
    parser.add_argument("--serial",default="DEMO-BOARD-01")
    parser.add_argument("--side",choices=("TOP","BOTTOM"),default="TOP")
    parser.add_argument("--component",default="R7")
    parser.add_argument("--attempt",type=int,default=2)
    parser.add_argument("--question")
    args=parser.parse_args()
    for name in (NAMES if args.name=="all" else [args.name]):
        directory=args.out/name
        directory.mkdir(parents=True,exist_ok=True)
        # Each execution gets an independent spool while earlier artifacts remain inspectable.
        import tempfile
        dest=Path(tempfile.mkdtemp(prefix="run-",dir=directory))
        q=args.question or ("reiniciar equipo" if name=="juno" else "tickets asignados")
        result=run(name,dest,args.serial,args.side,args.component,args.attempt,q)
        print(name, dest, json.dumps(result,ensure_ascii=True))
