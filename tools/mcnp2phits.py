# MCNP -> PHITS converter used for the bundled ORNL phantoms (phitskit/data/ornl).
# Source: MCNP-4B inputs of D. Krstic and D. Nikezic, Comput. Phys. Commun. 176 (2007) 33-37.
# Usage: python mcnp2phits.py <folder with MCNP inputs> <output folder>
import re, sys, math, os
ZSYM={1:'H',6:'C',7:'N',8:'O',9:'F',11:'Na',12:'Mg',14:'Si',15:'P',16:'S',17:'Cl',19:'K',20:'Ca',26:'Fe',30:'Zn',37:'Rb',38:'Sr',40:'Zr',55:'Cs',82:'Pb'}
TISSUE_MATS={3,4,5}          # ORNL tissues: MCNP gave mass % as positive -> write as mass fraction
def is_comment(l): return re.match(r'^\s{0,4}[cC](\s|$)',l) is not None
def split_cmt(l):
    i=l.find('$'); return (l,'') if i<0 else (l[:i],l[i+1:].strip())
def cards(lines):
    """join MCNP continuation (& or >=5 leading blanks); return list of (text, comment)"""
    out=[]; pend=None
    for l in lines:
        if is_comment(l): continue
        body,cm=split_cmt(l.expandtabs())
        if not body.strip() and not cm: continue
        cont = pend is not None and (pend[2] or body.startswith('     '))
        amp = body.rstrip().endswith('&')
        if amp: body=body.rstrip()[:-1]
        if cont:
            pend[0]+=' '+body.strip(); pend[1]=(pend[1]+' '+cm).strip(); pend[2]=amp
        else:
            if pend: out.append(pend)
            pend=[body.strip(),cm,amp]
    if pend: out.append(pend)
    return [(a,b) for a,b,_ in out if a.strip()]
def wrap(head,body,cm,width=78,ind=6):
    toks=body.split(); lines=[]; cur=head
    for t in toks:
        if len(cur)+1+len(t)>width and cur.strip()!=head.strip():
            lines.append(cur); cur=' '*ind+t
        else: cur=(cur+' '+t) if cur else t
    lines.append(cur)
    if cm: lines[-1]=lines[-1].ljust(58)+' $ '+cm
    return '\n'.join(lines)
def tally_list(spec):
    """MCNP F-card cell list -> PHITS reg items (groups in parentheses, 't' = total)"""
    items=re.findall(r'\([^)]*\)|\S+',spec); res=[]
    for it in items:
        if it.lower()=='t':
            cells=' '.join(x.strip('()') for x in res)
            if len(cells.split())>1: res.append('( '+' '.join(cells.split())+' )')
        elif it.startswith('('): res.append('( '+' '.join(it[1:-1].split())+' )')
        else: res.append(it)
    return res
def convert(path,name):
    raw=open(path,encoding='latin-1').read().replace('\r','').split('\n')
    title=next((re.sub(r'^\s*c\s+','',l) for l in raw if re.match(r'^\s*c\s+Input file',l,re.I)),name)
    # blocks: skip leading blank lines; cell block ends at first blank line after a cell card
    i=0; blocks=[[]]
    started=False
    for l in raw:
        if not l.strip():
            if started and blocks[-1]: blocks.append([])
            continue
        if not is_comment(l): started=True
        blocks[-1].append(l)
    blocks=[b for b in blocks if any(not is_comment(x) for x in b)]
    cellc,surfc,datac=cards(blocks[0]),cards(blocks[1]),cards(sum(blocks[2:],[]))
    # ---- cells
    cells=[];cell_out=[]
    for txt,cm in cellc:
        t=re.sub(r'imp:\w+=\S+','',txt,flags=re.I).split()
        num,mat=t[0],t[1]; imp0=re.search(r'imp:\w+=0\b',txt,re.I)
        if mat=='0': dens=''; geo=t[2:]
        else: dens=t[2]; geo=t[3:]
        if imp0: mat,dens=' -1',''; cm=cm or 'outer void'
        cells.append(num)
        head=f'{num:<4}{mat:>3} {dens:<9}'
        cell_out.append(wrap(head,' '.join(geo),cm))
    # ---- surfaces
    surf_out=[]; S={}
    for txt,cm in surfc:
        t=txt.split(); S[t[0]]=t
        if t[1].isdigit(): head=f'{t[0]:<5} {t[1]} {t[2]:<4}'; rest=t[3:]
        else: head=f'{t[0]:<5}   {t[1]:<4}'; rest=t[2:]
        surf_out.append(wrap(head,' '.join(rest),cm,width=88,ind=11))
    # ---- data
    D={}; trs=[]; mats={}; tallies=[]; vol=None
    for txt,cm in datac:
        k=txt.split()[0].lower()
        if re.match(r'^\*?tr\d+$',k): trs.append(txt.split())
        elif re.match(r'^m\d+$',k): mats[int(k[1:])]=(txt.split()[1:],cm)
        elif re.match(r'^f\d+:',k): tallies.append((int(re.match(r'f(\d+)',k).group(1)),txt.split(None,1)[1],cm))
        elif k=='vol': vol=txt.split()[1:]
        else: D[k]=txt.split()[1:]
    sd=' '.join(D['sdef']); pos=re.search(r'pos\s+(\S+)\s+(\S+)\s+(\S+)',sd).groups()
    erg=float(D['si1'][-1]); r2=float(D['si2'][-1]); sp1=D.get('sp1',['1'])[-1]
    nps=int(float(D['nps'][0]))
    # ---- volumes
    vols=[]
    for c,v in zip(cells,vol):
        if v.lower()!='j': vols.append((c,v))
    if cells[0]=='1' and not any(c=='1' for c,_ in vols): vols.insert(0,('1',f'{4/3*math.pi*r2**3:.5f}'))
    # ---- materials
    mat_out=[]
    for n in sorted(mats):
        toks,cm=mats[n]; pairs=[]
        for z,f in zip(toks[0::2],toks[1::2]):
            Z=int(z)//1000
            fs=f if not (n in TISSUE_MATS and not f.startswith('-')) else '-'+f
            pairs.append(f'{ZSYM[Z]:<2} {fs:<11}')
        note=cm+(' (mass fraction)' if n in TISSUE_MATS else '')
        rows=[pairs[i:i+4] for i in range(0,len(pairs),4)]
        txt='\n'.join((f'mat[{n}]'.ljust(9) if j==0 else ' '*9)+'  '.join(r) for j,r in enumerate(rows))
        mat_out.append(txt.ljust(70)+(' $ '+note.strip() if note.strip() else ''))
    # ---- transforms
    tr_out=[]
    for t in trs:
        nums=t[1:]
        if len(nums)==12: nums=nums+['1']
        if name=='AGE05' and t[0].lower()=='tr2' and nums[3:6]==['0.5105','0.8599','0']:
            nums[3:9]=['0.5105','-0.8599','0','0.8599','0.5105','0']   # source typo: right adrenal must mirror tr1
            tr_out.append(f' {t[0]:<5}'+' '.join(nums)+'   $ right adrenal: mirrored tr1 (MCNP source had tr1 rotation)'); continue
        tr_out.append(f' {t[0]:<5}'+' '.join(nums))
    # ---- tallies
    f4=[];f6=[]
    for n,spec,cm in sorted(tallies):
        tgt=f4 if n%10==4 else f6 if n%10==6 else None
        if tgt is None: continue
        for it in tally_list(spec):
            if it not in tgt: tgt.append(it)
    # ---- 2D mesh extent (all objects except air/void)
    def sq_half(s,idx): t=S[s]; return math.sqrt(-float(t[8])/float(t[2+idx]))
    xh=sq_half('11',0); yh=sq_half('11',1)
    zb=float(S['4'][2]); t24=S['24']; ztop=float(t24[11])+math.sqrt(-float(t24[8])/float(t24[4]))
    sx,sy,sz=map(float,pos)
    step=max(0.25,round(xh/20/0.25)*0.25)
    def rng(a,b): a=math.floor(a/step)*step; b=math.ceil(b/step)*step; return a,b,int(round((b-a)/step))
    X=rng(-xh-2,xh+2); Y=rng(min(sy-r2,-yh)-2,yh+2); Z=rng(zb-2,max(ztop,sz+r2)+2)
    ys=yh  # coronal slab half thickness
    def reglist(items,ind=13):
        return wrap('',' '.join(i.replace(' ','\x00') for i in items),'',width=74,ind=ind).replace('\x00',' ')
    maxbch=10; maxcas=nps//maxbch
    o=[]
    o.append(f'[ Title ]\n{title}\nConverted from MCNP to PHITS. Organ fluence and dose, 2D [T-Track] maps, geometry views.\n')
    o.append(f'''[ Parameters ]
 icntl    = {0:>11}     $ (D=0) 0: transport, 8: geometry check (GSH)
 maxcas   = {maxcas:>11}     $ (D=10) number of particles per one batch
 maxbch   = {maxbch:>11}     $ (D=10) number of batches (total {nps:.0E} = MCNP nps)
 negs     = {-1:>11}     $ photon-only transport (= MCNP mode p)
                            $ photon dose in [T-Deposit] by kerma approximation
''')
    o.append(f'''[ Source ]
   s-type =   9             $ sphere / spherical shell source (cell 1)
     proj =  photon         $ kind of incident particle
       x0 = {pos[0]:<14}$ x of sphere centre [cm]
       y0 = {pos[1]:<14}$ y of sphere centre [cm]
       z0 = {pos[2]:<14}$ z of sphere centre [cm]
       r1 =   0.0           $ inner radius [cm] (0 = full sphere)
       r2 = {r2:<14g}$ outer radius [cm] (= surface 1)
      dir =  all            $ isotropic emission
       e0 = {erg:<14g}$ Cs-137 (Ba-137m) gamma energy [MeV]
  totfact =   1.0           $ set {sp1} for results per Cs-137 decay (MCNP sp1)
''')
    o.append('[ Material ]\n'+'\n'.join(mat_out)+'\n')
    o.append('[ Transform ]\n'+'\n'.join(tr_out)+'\n')
    o.append('[ Surface ]\n'+'\n'.join(surf_out)+'\n')
    o.append('[ Cell ]\n'+'\n'.join(cell_out)+'\n')
    o.append('[ Volume ]\n reg    vol\n'+'\n'.join(f' {c:<6} {v}' for c,v in vols)+'\n')
    o.append(f'''[ T-Track ]
    title = Organ-averaged photon fluence (MCNP F4 equivalent)
     mesh =  reg            $ mesh type is region-wise
      reg = {reglist(f4)}
   e-type =    2            $ e-mesh is linear given by emin, emax and ne
       ne =    1            $ number of e-mesh points
     emin =    0.0          $ minimum energy [MeV]
     emax =    1.0          $ maximum energy [MeV]
     unit =    1            $ unit is [1/cm^2/source]
     axis =  reg            $ axis of output
     file = track_organs.out
     part =  photon
   epsout =    1            $ (D=0) generate eps file by ANGEL
''')
    o.append(f'''[ T-Deposit ]
    title = Organ absorbed dose (MCNP F6 equivalent)
     mesh =  reg            $ mesh type is region-wise
      reg = {reglist(f6)}
   output =  dose           $ deposited energy as dose
     unit =    0            $ unit is [Gy/source]
     axis =  reg            $ axis of output
     file = deposit_organs.out
     part =  all
   epsout =    1            $ (D=0) generate eps file by ANGEL
''')
    def lin(a,R): return f'''   {a}-type =    2            $ {a}-mesh is linear given by {a}min, {a}max and n{a}
       n{a} = {R[2]:>4}            $ number of {a}-mesh points
     {a}min = {R[0]:<14g}$ minimum value of {a}-mesh points
     {a}max = {R[1]:<14g}$ maximum value of {a}-mesh points'''
    def one(a,lo,hi): return f'''   {a}-type =    1            $ {a}-mesh is given by the below data
       n{a} =    1            $ number of {a}-mesh points
           {lo:g}  {hi:g}'''
    def track(title,xm,ym,zm,axis):
        return f'''[ T-Track ]
    title = {title}
     mesh =  xyz            $ mesh type is xyz scoring mesh
{xm}
{ym}
{zm}
     part =  photon
   e-type =    1            $ e-mesh is given by the below data
       ne =    1            $ number of e-mesh points
            0.0  1.0
     unit =    1            $ unit is [1/cm^2/source]
     axis =   {axis}            $ axis of output
     file = track_{axis}.out    $ file name of output for the above axis
    gshow =    1            $ 0: no 1:bnd, 2:bnd+mat, 3:bnd+reg 4:bnd+lat
   epsout =    1            $ (D=0) generate eps file by ANGEL
'''
    hx=step; zs=round(sz,3); eps=0.01   # keep slab mid-planes off x=0, y=0, z=source surfaces
    o.append(track(f'Photon fluence - sagittal (yz, x = {-hx:g} to {hx:g} cm)',one('x',round(-hx+eps,3),round(hx+eps,3)),lin('y',Y),lin('z',Z),'yz'))
    o.append(track(f'Photon fluence - coronal (xz, y = {-ys:.3g} to {ys:.3g} cm)',lin('x',X),one('y',round(-ys+eps,3),round(ys+eps,3)),lin('z',Z),'xz'))
    o.append(track(f'Photon fluence - transverse at source height (xy, z = {zs-1.5:g} to {zs+1.5:g} cm)',lin('x',X),lin('y',Y),one('z',round(zs-1.5+eps,3),round(zs+1.5+eps,3)),'xy'))
    g=step/2; ge=0.01
    def gs(title,xm,ym,zm,axis): return f'''[ T-Gshow ]
    title = {title}
     mesh =  xyz
{xm}
{ym}
{zm}
     axis =   {axis}
   output =    2            $ region boundary + material colour
     file = gshow_{axis}.out
   epsout =    1
'''
    X2=(X[0],X[1],X[2]*2); Y2=(Y[0],Y[1],Y[2]*2); Z2=(Z[0],Z[1],Z[2]*2)
    o.append(gs('Geometry - sagittal (x = 0.01)',one('x',round(-g+ge,3),round(g+ge,3)),lin('y',Y2),lin('z',Z2),'yz'))
    o.append(gs('Geometry - coronal (y = 0.01)',lin('x',X2),one('y',round(-g+ge,3),round(g+ge,3)),lin('z',Z2),'xz'))
    o.append('[ End ]\n')
    info=dict(cells=len(cells),surfs=len(S),vols=len(vols),volcount=len(vol),f4=len(f4),f6=len(f6),pos=pos,X=X,Y=Y,Z=Z,step=step)
    return '\n'.join(o),info
if __name__=='__main__':
    src,dst=sys.argv[1],sys.argv[2]
    for f in sorted(os.listdir(src)):
        txt,info=convert(os.path.join(src,f),f)
        d=os.path.join(dst,f); os.makedirs(d,exist_ok=True)
        open(os.path.join(d,f+'_phits.inp'),'w',newline='\r\n').write(txt)
        print(f,info)
