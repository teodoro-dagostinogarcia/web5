from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent/'assets/python'))
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from fontTools.ttLib import TTFont as FTFont
from fontTools.varLib.instancer import instantiateVariableFont
from PIL import Image
import json

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'output/pdf'
MM=72/25.4
BLUE='#042146'; IVORY='#FAF4E5'; GOLD='#E4AF33'; GREEN='#1D593B'
for file,name,axes in [('LibreBaskerville.ttf','Libre',{'wght':400}),('Inter.ttf','Inter',{'wght':400,'opsz':24}),('Inter.ttf','InterBold',{'wght':700,'opsz':24})]:
    font=instantiateVariableFont(FTFont(OUT/'assets'/file),axes,inplace=False)
    dest=OUT/'assets'/f'{name}-static.ttf'; font.save(dest)
    pdfmetrics.registerFont(TTFont(name,str(dest)))
qr=Path('C:/Users/teodorodg/Downloads/qr-code.png')
photo=ROOT/'images/editorial/playing_in_the_parks.jpg'
crest=ROOT/'OUCC_CREST.png'

def rect(c,x,y,w,h,col,H=420):
    c.setFillColor(HexColor(col)); c.rect(x*MM,(H-y-h)*MM,w*MM,h*MM,fill=1,stroke=0)
def text(c,x,y,s,size=16,font='Inter',col=BLUE,H=420):
    c.setFillColor(HexColor(col)); c.setFont(font,size); c.drawString(x*MM,(H-y)*MM,s)
def pic(c,path,x,y,w,h,H=420,crop=False):
    im=Image.open(path)
    if crop:
        ratio=w/h; iw,ih=im.size
        if iw/ih>ratio:
            nw=ih*ratio; im=im.crop(((iw-nw)/2,0,(iw+nw)/2,ih))
        else:
            nh=iw/ratio; im=im.crop((0,(ih-nh)/2,iw,(ih+nh)/2))
    c.drawImage(ImageReader(im),x*MM,(H-y-h)*MM,w*MM,h*MM,mask='auto')

c=canvas.Canvas(str(OUT/'ouacc-freshers-A3.pdf'),pagesize=(297*MM,420*MM))
c.setTitle('OUACC | Freshers mailing list | A3')
rect(c,0,0,297,420,IVORY)
rect(c,10,10,277,110,BLUE)
pic(c,crest,20,19,18,23)
text(c,45,28,'OXFORD UNIVERSITY',17,'InterBold',IVORY)
text(c,45,37,'ASSOCIATION CROQUET CLUB',17,'InterBold',IVORY)
text(c,20,76,'Croquet.',78,'Libre',IVORY)
text(c,21,93,'Your next Oxford tradition.',25,'Libre',IVORY)
text(c,21,110,'Association croquet in Oxford since 1867',17,'Inter',GOLD)
pic(c,photo,10,124,277,99,crop=True)
rect(c,10,223,277,2,GOLD)
for x,heading,lines in [(20,'A Half Blue sport',['Compete for Oxford.']),(111,'Club fixtures',['Play against other clubs.']),(202,'Oxford v Cambridge',['Annual Varsity match.'])]:
    text(c,x,239,heading,16,'InterBold')
    for i,line in enumerate(lines): text(c,x,248+i*7,line,13)
text(c,20,265,'Beginners welcome. Courts, equipment and coaching in University Parks.',15)
rect(c,10,278,277,132,BLUE)
text(c,20,296,'Join the mailing list',31,'Libre',IVORY)
text(c,20,309,'Membership is currently closed.',18,'InterBold',GOLD)
text(c,20,319,'Sign up to hear when a limited number of memberships',16,'Inter',IVORY)
text(c,20,327,'are released this term.',16,'Inter',IVORY)
rect(c,20,338,65,65,'#FFFFFF')
pic(c,qr,22,340,61,61)
for y,num,heading,lines in [(347,'1','Scan the QR code',['Open the email it prepares on your phone.']),(366,'2','Send the prepared email',['Keep the recipient and subject as shown.']),(385,'3','Confirm your signup',['Click the link in the email you receive back.'])]:
    text(c,96,y,num,21,'InterBold',GOLD)
    text(c,109,y,heading,17,'InterBold',IVORY)
    for i,line in enumerate(lines): text(c,109,y+7+i*6,line,13,'Inter',IVORY)
text(c,109,400,'No reply? Check your junk or spam folder.',12,'Inter',GOLD)
c.showPage(); c.save()

# Three distinct thumbnail sketches, retained as a comparison sheet.
c=canvas.Canvas(str(OUT/'ouacc-layout-sketches.pdf'),pagesize=(420*MM,297*MM))
c.setTitle('OUACC | Three poster layout sketches')
rect(c,0,0,420,297,IVORY,H=297)
text(c,15,20,'Three directions for Freshers',25,'Libre',H=297)
text(c,15,31,'Oxford blue / ivory / gold  |  Website crest and photography',12,H=297)
for n,x in enumerate([15,152,289]):
    c.saveState(); c.translate(x*MM,47*MM); c.scale(.39,.39)
    rect(c,0,0,297,420,IVORY)
    if n==0:
        rect(c,0,0,297,150,BLUE); pic(c,crest,18,16,25,32)
        text(c,55,34,'OUACC',26,'InterBold',IVORY)
        text(c,18,95,'Croquet.',72,'Libre',IVORY)
        text(c,18,126,'Oxford since 1867',23,'Inter',GOLD)
        pic(c,photo,0,154,297,112,crop=True)
        text(c,18,289,'Half Blue / Fixtures / Varsity',19)
        rect(c,0,306,297,114,BLUE)
        text(c,18,330,'Join the mailing list',26,'Libre',IVORY)
        pic(c,qr,18,345,60,60)
        text(c,92,363,'Scan. Send. Confirm.',20,'InterBold',IVORY)
        text(c,92,386,'Membership alerts this term',14,'Inter',GOLD)
    elif n==1:
        pic(c,photo,0,0,297,245,crop=True)
        rect(c,0,0,297,55,BLUE); pic(c,crest,16,10,24,31)
        text(c,54,32,'OUACC',30,'InterBold',IVORY)
        rect(c,0,195,297,64,BLUE)
        text(c,16,235,'Play for Oxford.',35,'Libre',IVORY)
        text(c,16,282,'Association croquet since 1867',19)
        text(c,16,305,'Half Blue. Club fixtures. Varsity.',17)
        pic(c,qr,16,325,77,77)
        text(c,110,342,'Get membership',23,'InterBold')
        text(c,110,356,'alerts.',23,'InterBold')
        text(c,110,380,'Scan / Send / Confirm',16)
    else:
        rect(c,0,0,297,420,BLUE); pic(c,crest,116,17,65,82)
        text(c,22,142,'An Oxford',43,'Libre',IVORY)
        text(c,22,164,'tradition.',43,'Libre',IVORY)
        text(c,22,189,'Association croquet since 1867',19,'Inter',GOLD)
        text(c,22,218,'Half Blue / Fixtures / Varsity',18,'Inter',IVORY)
        rect(c,16,241,265,161,IVORY)
        text(c,30,273,'Join the mailing list',27,'Libre')
        pic(c,qr,30,292,88,88)
        text(c,137,318,'Scan.',24,'InterBold')
        text(c,137,343,'Send.',24,'InterBold')
        text(c,137,368,'Confirm.',24,'InterBold')
    c.restoreState()
    text(c,x,267,['01  Editorial / recommended','02  Photograph first','03  Heritage / minimal'][n],12,'InterBold',H=297)
text(c,15,284,'Concept sketches: the separate A3 poster contains the complete signup instructions and membership notice.',11,H=297)
c.showPage(); c.save()
print('Created poster and sketches')
