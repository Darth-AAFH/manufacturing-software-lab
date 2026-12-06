"""Synthetic inspection evidence, coordinates, image tiles and depth measurements."""
from pathlib import Path
from PIL import Image, ImageDraw
import zxingcpp


def draw_board(attempt,side):
    img=Image.new("RGB",(168,96),"#153b36")
    draw=ImageDraw.Draw(img)
    draw.rectangle((16,38,68,78),outline="#d5b477",width=3)
    draw.rectangle((98,38,145,78),outline="#7cbaa5",width=3)
    draw.text((10,7),f"DEMO  {side}  PASS {attempt}",fill="white")
    draw.text((29,51),"R7",fill="white")
    draw.text((110,51),"C3",fill="white")
    return img


def observation(db, out, pass_id):
    row=db.execute("""SELECT p.id,p.serial,p.attempt,p.side,f.component,f.evidence
                      FROM findings f JOIN passes p ON p.id=f.pass_id
                      WHERE p.id=? AND f.component='R7'""",(pass_id,)).fetchone()
    if row is None:
        return None
    image=row["evidence"]+".png"
    draw_board(row["attempt"],row["side"]).save(out/image)
    return dict(row,image=image)


def findings(db,out,serial):
    ids=db.execute("SELECT id FROM passes WHERE serial=? ORDER BY id",(serial,))
    return [observation(db,out,row[0]) for row in ids]


def cad(out, side):
    coords=[("TOP","R7",24,45),("TOP","C3",112,70),("BOTTOM","D2",42,20)]
    parts=[(ref,x if side=="TOP" else 160-x,y) for face,ref,x,y in coords if face==side]
    elements=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 160 100"><rect width="160" height="100" fill="#183a37"/>']
    for label,x,y in parts:
        elements.append(f'<circle cx="{x}" cy="{y}" r="4" fill="#e2bb75"/><text x="{x+5}" y="{y}" fill="white">{label}</text>')
    (out/"map.svg").write_text("".join(elements)+"</svg>")
    return {"side":side,"projected":parts,"map":"map.svg"}


def depth(out):
    heights=[[2,4,6,4,2],[2,5,12,6,2],[2,3,5,3,2]]
    row=heights[1]
    image=Image.new("L",(5,3))
    image.putdata([h*16 for line in heights for h in line])
    image.resize((150,90),Image.Resampling.NEAREST).save(out/"depth.png")
    return {"middle_profile_um":row,"peak_above_edge_um":max(row)-min(row),"image":"depth.png"}


def mosaic(out):
    reference=draw_board(1,"TOP")
    tiles=[(84,reference.crop((84,0,168,96))),(0,reference.crop((0,0,84,96)))]
    assembled=Image.new("RGB",reference.size)
    for x,tile in tiles:
        assembled.paste(tile,(x,0))
    assembled.save(out/"mosaic.png")
    return {"tiles":len(tiles),"matches_reference":assembled.tobytes()==reference.tobytes(),"image":"mosaic.png"}


def region(out,component):
    where={"R7":(16,38,69,79),"C3":(98,38,146,79)}
    if component not in where:
        return {"found":False}
    draw_board(2,"TOP").crop(where[component]).save(out/"region.png")
    return {"found":True,"component":component,"bounds_px":where[component],"image":"region.png"}


def data_matrix(out,serial):
    code=zxingcpp.create_barcode(serial,zxingcpp.BarcodeFormat.DataMatrix)
    image=Image.fromarray(zxingcpp.write_barcode_to_image(code,scale=5))
    image.save(out/"matrix.png")
    recovered=zxingcpp.read_barcode(Image.open(out/"matrix.png"),formats=zxingcpp.BarcodeFormat.DataMatrix)
    return {"written":serial,"decoded":recovered.text,"image":"matrix.png"}


def segment(out):
    from PIL import ImageChops
    pic=Image.new("L",(48,48),20)
    draw=ImageDraw.Draw(pic)
    draw.ellipse((10,10,38,38),fill=180)
    draw.ellipse((20,18,30,30),fill=220)
    masks=[pic.point(lambda v,t=t: 255 if v>=t else 0) for t in (100,200)]
    intersection=ImageChops.darker(*masks).histogram()[255]
    union=ImageChops.lighter(*masks).histogram()[255]
    masks[0].save(out/"mask-a.png")
    masks[1].save(out/"mask-b.png")
    return {"intersection":intersection,"union":union,"iou":round(intersection/union,3),"images":["mask-a.png","mask-b.png"]}
