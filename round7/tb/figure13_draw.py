"""Draw both Hogervorst cores. Repeated node labels join the physically separate panels."""
import argparse
from pathlib import Path
import subprocess

from draw import ROUND, Panel, bias, driver, emit


def vertical(g, pin, y):
    x = g.pins[pin][0][0]
    net = g.net(pin)
    g.line(net, pin, (x, y))
    g.mark(net, x, y)


def bus(g, net, pins, y):
    ends = [g.pins[pin][0][0] for pin in pins]
    for pin, x in zip(pins, ends):
        g.line(net, pin, (x, y))
    g.line(net, (min(ends), y), (max(ends), y))
    g.mark(net, min(ends), y)


def bias_with_switch(g):
    bias(g)
    for name,y in [('RswH',20),('RswL',48)]:
        g.part(name,85,y,'L')
    vertical(g,'RswH.p',9)
    g.chain('RswH.n RswL.p')
    g.mark('VSWN',85,34)
    vertical(g,'RswL.n',59)


def front(g, tag):
    def m(i):
        return 'M'+tag+str(i)
    for i,x,y,f in [(31,11,10,'L'),(30,11,31,'R'),(29,33,31,'R'),('DT',22,66,'L'),
                    (6,65,10,'R'),(7,88,10,'L'),(9,65,88,'R'),(10,88,88,'L'),
                    ('TP',120,10,'L'),('TN',120,88,'L'),(8,101,38,'L'),(5,101,61,'L'),
                    (1,137,36,'L'),(2,165,36,'R'),(3,137,64,'L'),(4,165,64,'R')]:
        g.part(m(i),x,y,f)
    g.rail('VDD',0,' '.join(m(i)+'.'+pin for i,pin in [(31,'s'),(29,'d'),(6,'s'),(7,'s'),('TP','s')]))
    g.rail('VSS',99,' '.join(m(i)+'.s' for i in ('DT',9,10,'TN')))
    g.chain(m(31)+'.d '+m(30)+'.d')
    g.diode(m(31))
    g.mark(tag+'sw',11,21)
    for i in (30,29,'DT','TP','TN',5,8,1,2,3,4):
        g.stub(m(i)+'.g')
    bus(g,tag+'det',[m(30)+'.s',m(29)+'.s',m('DT')+'.d'],48)
    for ref,copy,y,j in [(6,7,10,18),(9,10,88,80)]:
        g.chain(m(ref)+'.g '+m(copy)+'.g')
        g.diode(m(ref))
        vertical(g,m(ref)+'.d',j)
    # Fold outputs and switch drains continue onto the summing and mirror panels by name.
    for i,y in [(8,45),(5,54),(1,43),(2,43),(3,57),(4,57)]:
        vertical(g,m(i)+'.d',y)
    for ids,y in [([7,'TP',8,1,2],25),([10,'TN',5,3,4],75)]:
        pins=[m(i)+('.d' if i in (7,10,'TP','TN') else '.s') for i in ids]
        bus(g,g.net(pins[0]),pins,y)


def summing(g, tag):
    def m(i):
        return 'M'+tag+str(i)
    po,no,out,up,lo=('M44','M36','VOP','VON1','net17') if tag=='A' else ('M43','M42','VON','VOP1','net18')
    for i,x,y,f in [(11,10,10,'R'),(12,57,10,'L'),(13,10,32,'L'),(14,57,32,'R'),
                    (15,10,69,'L'),(16,57,69,'R'),(17,10,90,'R'),(18,57,90,'L'),
                    (27,6,51,'L'),(28,21,51,'R'),(19,52,51,'L'),(20,68,51,'R')]:
        g.part(m(i),x,y,f)
    for n,x,y in [(po,111,32),(no,111,69)]:
        g.part(n,x,y,'L')
    g.rail('VDD',0,' '.join([m(11)+'.s',m(12)+'.s',po+'.s']))
    g.rail('VSS',101,' '.join([m(17)+'.s',m(18)+'.s',no+'.s']))
    for i,j,y in [(11,13,21),(12,14,21),(15,17,78),(16,18,78)]:
        pins=(m(i)+'.d',m(j)+'.s') if i<15 else (m(i)+'.s',m(j)+'.d')
        g.chain(' '.join(pins))
        g.mark(g.net(pins[0]),g.parts[m(i)][0],y)
    for i,j,px,y in [(11,12,33,10),(17,18,36,90)]:
        g.chain(m(i)+'.g '+m(j)+'.g')
        sy=40 if i==11 else 61
        g.line(g.net(m(i)+'.g'),(px,y),(px,sy),(10,sy))
    for i in (13,14,15,16,27,28,19,20):
        g.stub(m(i)+'.g')
    for i,j,k,h,x in [(13,27,28,15,10),(14,19,20,16,57)]:
        bus(g,g.net(m(i)+'.d'),[m(i)+'.d',m(j)+'.d',m(k)+'.s'],40)
        bus(g,g.net(m(h)+'.d'),[m(h)+'.d',m(j)+'.s',m(k)+'.d'],61)
    g.chain(po+'.d '+no+'.d')
    g.mark(out,111,50)
    for z,n,y,gy,net,via in [('p',po,41,32,up,40),('n',no,59,69,lo,61)]:
        cap='CM'+z+tag
        g.part(cap,96,y,'H')
        g.line(net,(68,via),(81,via),(81,gy),n+'.g')
        g.line(net,(85,gy),(85,y),cap+'.p')
        g.line(out,cap+'.n',(111,y))


def regulator(g):
    for n,x,y,f in [('R0',4,14,'L'),('R1',4,48,'L'),('M62',34,10,'R'),('M63',62,10,'L'),
                    ('M45',34,36,'L'),('M46',62,36,'R'),('M59',47,62,'L'),
                    ('McPA',99,15,'L'),('McNA',99,51,'L'),('McPB',126,15,'L'),('McNB',126,51,'L')]:
        g.part(n,x,y,f)
    vertical(g,'R0.p',4)
    vertical(g,'R1.n',58)
    g.chain('R0.n R1.p')
    g.mark('VOC',4,31)
    g.rail('VDD',0,'M62.s M63.s McPA.s McPB.s')
    g.rail('VSS',76,'M59.s McNA.s McNB.s')
    for pins in ['M62.d M45.d','M63.d M46.d','M62.g M63.g','McPA.d McNA.d','McPB.d McNB.d']:
        g.chain(pins)
    g.diode('M62')
    g.mark('VCMFB',62,22)
    bus(g,'net23',['M45.s','M46.s','M59.d'],47)
    for n in ('M45','M46','M59','McPA','McNA','McPB','McNB'):
        g.stub(n+'.g')
    for x,n in [(99,'VOP'),(126,'VON')]:
        g.mark(n,x,32)


def draw(dut, dest, rnl):
    rows={w[0]:w for line in dut.read_text().splitlines() if line.startswith(('M','R','C','I')) and (w:=line.split())}
    ports=['VDD','VIN','VIP','VON','VOP','VSS']
    panels=[]
    for name,fn,x,y,label in [('bias',bias_with_switch,0,0,'Reference and cascode bias'),('ab',driver,100,0,'Shared Class-AB replica'),
                               ('cm',regulator,165,0,'Single external output common-mode regulator')]:
        g=Panel(rows,name)
        fn(g)
        panels.append((g,x,y,label))
    for tag,y in [('A',108),('B',230)]:
        for fn,x,label in [(front,0,'Input pairs, switches, 3:1 mirrors and supply detector'),
                            (summing,192,'Summing mirrors, floating bias, Class-AB and Miller capacitors')]:
            g=Panel(rows,fn.__name__+tag)
            fn(g,tag)
            panels.append((g,x,y,tag+' - '+label))
    names=[n for g,*_ in panels for n in g.parts]
    assert len(names)==len(set(names)) and set(names)==set(rows)
    dest.mkdir(parents=True,exist_ok=True)
    net=dest/'ota.sp'
    net.write_text(emit(panels,rows,'OTA',ports))
    subprocess.run([rnl,'check',str(net)],check=True)
    subprocess.run([rnl,'solve',str(net),'-o',str(dest/'solved')],check=True)
    solved=next((dest/'solved').rglob('*.sp'))
    subprocess.run([rnl,'check',str(solved)],check=True)
    subprocess.run([rnl,'render',str(solved),'-o',str(dest)],check=True)
    (dest/'ota.OTA.svg').replace(dest/'ota.svg')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('dest',type=Path)
    parser.add_argument('--rnl',default='rnl')
    parser.add_argument('--netlist',type=Path,default=ROUND/'netlists/figure13/ota.cir')
    args=parser.parse_args()
    draw(args.netlist,args.dest,args.rnl)
