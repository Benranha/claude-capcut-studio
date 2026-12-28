# Duet em 3D Premium: objetos em Blender (Cycles), texto e fundo por cima com OpenCV
import bpy, math, json, os, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
W,H,FPS=1080,1920,30; FD='/f/'
P=[w for f in json.load(open('/w/tempos.json'))['falas'] for w in f['pal']]; TOT=json.load(open('/w/tempos.json'))['total']
cl=lambda x:min(1,max(0,x))
def sv(x): x=cl(x); return x*x*(3-2*x)
def eo(x): x=cl(x); return 1-(1-x)**3
def eb(x): x=cl(x); c=1.5; return 1+(c+1)*(x-1)**3+c*(x-1)**2
mi=lambda a,b,k:a+(b-a)*k
S,C=math.sin,math.cos
# ---------------- materiais e pecas
MT={}
def mat(n,c=.5,met=0,ro=.4,coat=0,em=0):
    if n in MT: return MT[n]
    m=bpy.data.materials.new(n); m.use_nodes=True; b=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'); I=b.inputs
    I['Base Color'].default_value=(c,c,c,1); I['Metallic'].default_value=met; I['Roughness'].default_value=ro; I['Coat Weight'].default_value=coat
    if em: I['Emission Color'].default_value=(1,1,1,1); I['Emission Strength'].default_value=em
    m['b']=1; MT[n]=m; return m
def bs(n): return next(x for x in MT[n].node_tree.nodes if x.type=='BSDF_PRINCIPLED').inputs
def mats():
    MT.clear(); mat('cromo',.82,1,.16); mat('aco',.35,1,.3); mat('preto',.018,0,.28,.6); mat('grafite',.06,.3,.38,.3); mat('branco',.86,0,.38,.3); mat('papel',.82,0,.75); mat('papel2',.62,0,.75); mat('cinza',.3,0,.5)
    mat('vidro',.008,0,.06,1); mat('tinta',.012,0,.5); mat('luz',1,0,.5,0,1.0); mat('luz2',1,0,.5,0,3.0); mat('tela',.75,0,.5,0,.55); mat('tres',.012,0,.5)
def lig(o,m):
    bpy.context.collection.objects.link(o)
    if m: o.data.materials.append(MT[m])
    return o
def liso(me,a=35):
    for p in me.polygons: p.use_smooth=True
    me.set_sharp_from_angle(angle=math.radians(a))
def bev(o,w,s=4):
    if w: b=o.modifiers.new('b','BEVEL'); b.width=w; b.segments=s; b.limit_method='ANGLE'; b.angle_limit=math.radians(40); b.harden_normals=True
    return o
def pol(pts,d,m,b=.03):
    n=len(pts); v=[(x,-d/2,z) for x,z in pts]+[(x,d/2,z) for x,z in pts]
    f=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)]
    me=bpy.data.meshes.new('p'); me.from_pydata(v,[],f); me.update(); import bmesh; q=bmesh.new(); q.from_mesh(me); bmesh.ops.recalc_face_normals(q,faces=q.faces); q.to_mesh(me); q.free(); liso(me)
    return bev(lig(bpy.data.objects.new('p',me),m),b)
def rr(w,h,r,d,m,b=.03):
    r=min(r,w/2-.001,h/2-.001); pts=[]
    for cx,cz,a0 in ((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)):
        pts+=[(cx+r*C(math.radians(a0+k*9)),cz+r*S(math.radians(a0+k*9))) for k in range(11)]
    return pol(pts,d,m,b)
def cil(r,d,m,b=.03,n=160): return pol([(r*C(2*math.pi*k/n),r*S(2*math.pi*k/n)) for k in range(n)],d,m,b)
def tubo(pts,r,m,fecha=False):
    c=bpy.data.curves.new('c','CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=8; c.use_fill_caps=True; s=c.splines.new('POLY'); s.points.add(len(pts)-1); s.use_cyclic_u=fecha
    for p,q in zip(s.points,pts): p.co=(*q,1)
    s.use_smooth=True; return lig(bpy.data.objects.new('t',c),m)
def anel(R,r,m,n=160): return tubo([(R*C(2*math.pi*k/n),0,R*S(2*math.pi*k/n)) for k in range(n)],r,m,True)
def bola(r,m,meia=False):
    import bmesh; me=bpy.data.meshes.new('b'); q=bmesh.new(); bmesh.ops.create_uvsphere(q,u_segments=64,v_segments=40,radius=r)
    if meia: bmesh.ops.delete(q,geom=[v for v in q.verts if v.co.z<-.001],context='VERTS')
    q.to_mesh(me); q.free(); liso(me,80); return lig(bpy.data.objects.new('b',me),m)
FT={}
def tx(s,z,m,e=.012,peso='Bold',al='CENTER'):
    if peso not in FT: FT[peso]=bpy.data.fonts.load(FD+'InterDisplay-'+peso+'.otf')
    c=bpy.data.curves.new('x','FONT'); c.body=s; c.size=z; c.font=FT[peso]; c.extrude=e; c.align_x=al; c.align_y='CENTER'; o=lig(bpy.data.objects.new('x',c),m); o.rotation_euler=(math.pi/2,0,0); return o
def gr(*os_):
    g=bpy.data.objects.new('g',None); bpy.context.collection.objects.link(g)
    for o in os_: o.parent=g
    return g
def em(o,x=0,y=0,z=0,r=None,s=None):
    o.location=(x,y,z)
    if r: o.rotation_euler=[a+b for a,b in zip(o.rotation_euler,r)]
    if s: o.scale=(s,)*3 if not isinstance(s,tuple) else s
    return o
def pos(o,x,y,z,s=1,rx=0,ry=0,rz=0): o.location=(x,y,z); s=max(.0005,s); o.scale=(s,s,s); o.rotation_euler=[math.radians(v) for v in (rx,ry,rz)]
# ---------------- objetos
def relogio():
    R=1.3; g=[cil(R+.06,.62,'cromo',.08),em(anel(R+.02,.1,'cromo'),0,-.31),em(cil(R-.02,.05,'branco',0),0,-.3)]; N={}
    for i in range(60):
        a=i*math.pi/30; L=.13 if i%5==0 else .06; g.append(em(rr(.035 if i%5==0 else .015,L,.004,.012,'tinta',0),(R-.17)*S(a),-.332,(R-.17)*C(a),(0,a,0)))
    for i in range(1,13):
        a=i*math.pi/6; N[i]=em(tx(str(i),.3,'tres' if i==3 else 'tinta'),.88*S(a),-.335,.88*C(a)-.005); g.append(N[i])
    d10=em(cil(.2,.012,'tinta',0),.88*S(10*math.pi/6),-.331,.88*C(10*math.pi/6)); g.append(d10)
    for s_ in (-1,1):
        b=gr(em(bola(.5,'cromo',True),s=(1,1,.8)),em(cil(.5,.05,'aco',.01),r=(math.pi/2,0,0)),em(bola(.07,'aco'),0,0,.43)); em(b,s_*.78,0,1.32,(0,s_*.52,0)); g.append(b)
        g.append(tubo([(s_*.62,0,1.02),(s_*.76,0,1.34)],.05,'aco')); g.append(tubo([(s_*.7,0,-1.05),(s_*1.0,-.05,-1.62)],.08,'cromo')); g.append(em(bola(.12,'preto'),s_*1.0,-.05,-1.64))
    g.append(tubo([(.52*C(k*math.pi/24),0,1.62+.34*S(k*math.pi/24)) for k in range(25)],.05,'cromo')); m=gr(tubo([(0,0,0),(0,0,.42)],.03,'aco'),em(rr(.2,.1,.04,.12,'cromo'),0,0,.44)); em(m,0,0,1.3); g.append(m)
    hh=gr(em(rr(.1,.62,.05,.03,'tinta',.008),0,0,.24)); mm=gr(em(rr(.06,.98,.03,.03,'tinta',.008),0,0,.4)); em(hh,0,-.36); em(mm,0,-.4); g+=[hh,mm,em(cil(.085,.05,'cromo',.012),0,-.43)]
    o=gr(*g); return dict(o=o,h=hh,m=mm,d10=d10,n10=N[10],mar=m)
def hora(r,h): r['h'].rotation_euler=(0,h*math.pi/6,0); r['m'].rotation_euler=(0,(h%1)*2*math.pi,0)
def fone():
    b=rr(2.0,4.0,.34,.24,'cromo',.05); v=em(rr(1.9,3.9,.3,.02,'vidro',.006),0,-.125); il=em(rr(.5,.13,.065,.01,'preto',0),0,-.138,1.72)
    cam=gr(em(rr(.85,.85,.24,.06,'grafite',.02),0,0,0),*[em(cil(.17,.08,'preto',.02),x,.04,z) for x,z in ((-.2,.2),(-.2,-.2),(.2,0))]); em(cam,.45,.15,1.4)
    bt=em(rr(.05,.5,.02,.1,'aco',.01),1.01,0,.6); return gr(b,v,il,cam,bt)
def carta(m='papel',l=2.3,a=1.5,lin=True,sel='preto'):
    g=[rr(l,a,.05,.05,m,.012),em(pol([(-l/2+.04,a/2-.03),(l/2-.04,a/2-.03),(.06,-.08),(-.06,-.08)],.02,m,.008),0,-.034)]
    g+=[tubo([(-l/2+.06,-.03,-a/2+.05),(-.28,-.03,.08)],.006,'cinza'),tubo([(l/2-.06,-.03,-a/2+.05),(.28,-.03,.08)],.006,'cinza')]
    if lin: g.append(em(cil(.15,.03,sel,.01),0,-.055,-.08))
    return gr(*g)
def agenda():
    g=[rr(1.7,1.75,.12,.14,'branco'),em(rr(1.7,.45,.12,.15,'preto'),0,-.005,.66)]
    for x in (-.45,.45): g.append(em(anel(.09,.025,'cromo'),x,-.03,.9,(0,0,math.pi/2)))
    for i in range(4):
        for j in range(3): g.append(em(rr(.24,.24,.05,.02,'tinta' if (i,j)==(2,1) else 'papel2',.005),-.54+i*.36,-.08,.2-j*.36))
    return gr(*g)
def cancela():
    p=gr(rr(.55,1.7,.08,.5,'grafite'),em(rr(.63,.1,.04,.58,'cromo'),0,0,.86)); l=em(bola(.19,'luz2'),0,0,1.06); b=gr(*[em(rr(.5,.26,.02,.12,'preto' if i%2 else 'branco',.01),-.25-i*.5,0,0) for i in range(7)],em(cil(.17,.16,'cromo'),0,-.06)); em(b,0,-.34,.4); o=gr(p,l,b); return o,b,l
def cadeado():
    c=gr(rr(2.0,1.7,.26,.75,'cromo',.09),em(cil(.23,.05,'preto',.01),0,-.39,.1),em(rr(.16,.5,.05,.05,'preto',.01),0,-.39,-.16)); em(c,0,0,-.55)
    a=tubo([(-.6,0,0)]+[(-.6*C(k*math.pi/30),0,.65+.6*S(k*math.pi/30)) for k in range(31)]+[(.6,0,.12)],.15,'cromo'); return gr(c,a),a
def balao(w,h,m='branco'): return gr(rr(w,h,.22,.12,m,.03),em(pol([(-.2,0),(.2,0),(-.16,-.36)],.12,m,.02),-w/2+.55,0,-h/2+.04))
LOGO=[[-0.2381, 0.4942], [-0.2694, 0.4498], [-0.2578, 0.397], [-0.1672, 0.2455], [-0.1079, 0.1334], [-0.1178, 0.1301], [-0.3534, 0.3081], [-0.3979, 0.3114], [-0.4226, 0.2834], [-0.4176, 0.2438], [-0.3929, 0.2158], [-0.1161, 0.028], [-0.1013, 0.0148], [-0.103, 0.0099], [-0.131, 0.0082], [-0.2331, 0.0198], [-0.4572, 0.0346], [-0.4835, 0.0329], [-0.4984, 0.0214], [-0.5, 0.0099], [-0.4769, -0.0198], [-0.4572, -0.0247], [-0.1079, -0.0395], [-0.1046, -0.0511], [-0.1178, -0.0626], [-0.3072, -0.168], [-0.3764, -0.2158], [-0.3929, -0.2323], [-0.3946, -0.2619], [-0.3764, -0.2784], [-0.3303, -0.2735], [-0.0667, -0.1021], [-0.0601, -0.1054], [-0.2743, -0.3822], [-0.2776, -0.4102], [-0.2463, -0.425], [-0.2348, -0.4201], [-0.1606, -0.3427], [-0.0124, -0.14], [-0.0058, -0.1367], [-0.0025, -0.1417], [-0.0107, -0.168], [-0.0206, -0.2455], [-0.0634, -0.4481], [-0.0502, -0.4811], [-0.0272, -0.4992], [0.0025, -0.4893], [0.0157, -0.4745], [0.0437, -0.1746], [0.0486, -0.168], [0.0552, -0.1713], [0.0964, -0.2438], [0.1623, -0.3443], [0.2166, -0.4185], [0.2463, -0.4234], [0.2694, -0.4135], [0.2743, -0.4036], [0.271, -0.3591], [0.1557, -0.1862], [0.1557, -0.1746], [0.1639, -0.1763], [0.2825, -0.2784], [0.3666, -0.341], [0.383, -0.3427], [0.3946, -0.3245], [0.3896, -0.3031], [0.1557, -0.084], [0.159, -0.0791], [0.444, -0.1466], [0.4967, -0.1203], [0.5, -0.1038], [0.4786, -0.0741], [0.4473, -0.0544], [0.3254, -0.0445], [0.2331, -0.0445], [0.1755, -0.0395], [0.1606, -0.0346], [0.1672, -0.0297], [0.4819, 0.0412], [0.4967, 0.0741], [0.4934, 0.089], [0.4621, 0.1054], [0.3353, 0.0857], [0.2018, 0.056], [0.1886, 0.0593], [0.2183, 0.117], [0.355, 0.2965], [0.3666, 0.3443], [0.3369, 0.3871], [0.2941, 0.3871], [0.2759, 0.374], [0.2051, 0.2982], [0.098, 0.1598], [0.0799, 0.1466], [0.0766, 0.1582], [0.1145, 0.3509], [0.1277, 0.4481], [0.1079, 0.4745], [0.0881, 0.4843], [0.0552, 0.4662], [0.0387, 0.4283], [0.0107, 0.1203], [0.0041, 0.1186], [-0.0107, 0.1614], [-0.0997, 0.3344], [-0.1639, 0.4811], [-0.187, 0.4959], [-0.2249, 0.4992]]   # simbolo do Claude, contorno tirado do icone oficial do app
def logo(z,m='branco',d=.1): return pol([(x*z,y*z) for x,y in LOGO],d,m,.012)
DB=[[-0.1348,0.3158],[-0.1686,0.3047],[-0.196,0.2917],[-0.2148,0.2799],[-0.2357,0.2637],[-0.2585,0.2409],[-0.2767,0.2168],[-0.2904,0.194],[-0.3008,0.1725],[-0.3125,0.1413],[-0.3203,0.1133],[-0.3281,0.0723],[-0.3314,0.043],[-0.332,-0.0202],[-0.3275,-0.0573],[-0.319,-0.0931],[-0.3158,-0.1009],[-0.3034,-0.1126],[-0.2956,-0.125],[-0.291,-0.1393],[-0.2904,-0.1582],[-0.2767,-0.1797],[-0.2578,-0.2038],[-0.2272,-0.235],[-0.2025,-0.2559],[-0.179,-0.2728],[-0.1426,-0.2949],[-0.1081,-0.3112],[-0.0872,-0.319],[-0.0553,-0.3275],[-0.0241,-0.332],[0.0111,-0.3327],[0.0312,-0.3314],[0.071,-0.3236],[0.0957,-0.3158],[0.1335,-0.2995],[0.1608,-0.2845],[0.2142,-0.2487],[0.248,-0.2207],[0.2689,-0.2005],[0.3008,-0.1615],[0.3008,-0.1523],[0.2943,-0.1393],[0.2917,-0.127],[0.2917,-0.1152],[0.2943,-0.1029],[0.2988,-0.0924],[0.3047,-0.084],[0.3151,-0.0736],[0.3431,-0.0514],[0.3457,-0.041],[0.3464,-0.0065],[0.3431,0.0234],[0.3385,0.0456],[0.3275,0.0807],[0.3151,0.11],[0.2969,0.1439],[0.2728,0.1797],[0.2572,0.1992],[0.2285,0.2292],[0.2103,0.2448],[0.1947,0.2565],[0.1634,0.276],[0.1289,0.2923],[0.0938,0.3047],[0.0664,0.3118],[0.0202,0.3203],[-0.0182,0.3242],[-0.0638,0.3249],[-0.0885,0.3236]]; DS=[[[0.4232,-0.0234],[0.4167,-0.0124],[0.4082,-0.0065],[0.401,-0.0046],[0.3919,-0.0046],[0.3874,-0.0065],[0.377,-0.0156],[0.362,-0.0352],[0.3509,-0.0469],[0.3171,-0.0736],[0.2734,-0.1055],[0.2585,-0.1126],[0.2454,-0.1165],[0.2168,-0.1211],[0.1816,-0.1211],[0.1302,-0.1172],[0.1126,-0.1133],[0.1035,-0.1074],[0.1029,-0.1016],[0.1432,-0.0482],[0.1634,-0.0169],[0.1732,0.0026],[0.179,0.0332],[0.1797,0.0547],[0.1784,0.071],[0.1745,0.0853],[0.1699,0.0944],[0.1549,0.112],[0.1413,0.1237],[0.1276,0.1322],[0.1159,0.1361],[0.1016,0.138],[0.0768,0.1367],[0.0638,0.1322],[0.0508,0.1243],[0.0312,0.1094],[0.0221,0.099],[0.0091,0.0768],[0,0.0573],[-0.0104,0.0254],[-0.0137,0],[-0.0137,-0.0215],[-0.0111,-0.0436],[-0.0039,-0.0651],[0.0182,-0.1022],[0.0176,-0.1061],[0.0143,-0.1094],[-0.0059,-0.1133],[-0.0397,-0.1133],[-0.0495,-0.1113],[-0.0885,-0.0977],[-0.1113,-0.0846],[-0.1302,-0.0703],[-0.1354,-0.0645],[-0.1341,-0.0592],[-0.123,-0.0469],[-0.1016,-0.0169],[-0.0879,0.0078],[-0.0749,0.0456],[-0.0723,0.0599],[-0.0723,0.0723],[-0.0768,0.0964],[-0.0833,0.1081],[-0.0879,0.1126],[-0.0983,0.1198],[-0.1107,0.125],[-0.123,0.1283],[-0.14,0.1289],[-0.1478,0.1276],[-0.1628,0.1198],[-0.1816,0.1029],[-0.2018,0.0736],[-0.2096,0.0553],[-0.2129,0.026],[-0.2135,-0.0143],[-0.2064,-0.0371],[-0.1947,-0.0586],[-0.1953,-0.0632],[-0.1986,-0.0664],[-0.2285,-0.0853],[-0.2454,-0.0931],[-0.2682,-0.1009],[-0.2871,-0.1055],[-0.3047,-0.1055],[-0.3333,-0.1016],[-0.3503,-0.097],[-0.3613,-0.0905],[-0.3724,-0.0866],[-0.3848,-0.084],[-0.3952,-0.0846],[-0.4017,-0.0905],[-0.4036,-0.0977],[-0.4036,-0.1081],[-0.401,-0.1165],[-0.3939,-0.1283],[-0.388,-0.1341],[-0.3743,-0.1426],[-0.36,-0.1471],[-0.3444,-0.1497],[-0.3105,-0.151],[-0.2923,-0.1491],[-0.2643,-0.1432],[-0.2292,-0.1315],[-0.2018,-0.1159],[-0.1771,-0.0977],[-0.1693,-0.0951],[-0.1497,-0.1113],[-0.1217,-0.1276],[-0.0859,-0.1426],[-0.0697,-0.1471],[-0.0456,-0.151],[-0.0104,-0.151],[0.0241,-0.1439],[0.0475,-0.1341],[0.0521,-0.1335],[0.0911,-0.1549],[0.1198,-0.166],[0.1361,-0.1706],[0.1732,-0.1745],[0.2155,-0.1738],[0.2422,-0.1706],[0.2702,-0.1628],[0.3021,-0.1465],[0.349,-0.1146],[0.3711,-0.0957],[0.416,-0.0488],[0.4206,-0.041]],[[-0.1152,0.0905],[-0.1087,0.0859],[-0.1061,0.0807],[-0.1061,0.0703],[-0.1094,0.0475],[-0.1133,0.0326],[-0.1289,0.0013],[-0.1374,-0.0117],[-0.1523,-0.0293],[-0.1582,-0.0312],[-0.1654,-0.0228],[-0.1699,-0.0072],[-0.1699,0.0247],[-0.1673,0.0482],[-0.1602,0.0645],[-0.1523,0.0768],[-0.1426,0.0879],[-0.1315,0.0924]],[[0.1009,0.1009],[0.1126,0.0977],[0.1217,0.0931],[0.1315,0.0846],[0.1367,0.0762],[0.1406,0.0658],[0.1426,0.0534],[0.1426,0.0124],[0.1406,0.0052],[0.1354,-0.0046],[0.1126,-0.0378],[0.0964,-0.0579],[0.0781,-0.0736],[0.0677,-0.0781],[0.0573,-0.0781],[0.0495,-0.0716],[0.0384,-0.056],[0.0267,-0.0299],[0.0241,-0.0176],[0.0247,0.0111],[0.0267,0.0247],[0.0384,0.0573],[0.0508,0.0794],[0.0625,0.0892],[0.0788,0.099],[0.0872,0.1016]]]   # simbolo do Claude Duet, contorno do icone oficial do app
def plano(cs,z,m,d):
    c=bpy.data.curves.new('l','CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=d/2
    for p in cs:
        s=c.splines.new('POLY'); s.points.add(len(p)-1); s.use_cyclic_u=True
        for q,(x,y) in zip(s.points,p): q.co=(x*z,y*z,0,1)
    o=lig(bpy.data.objects.new('l',c),m); o.rotation_euler=(math.pi/2,0,0); return o
def duet(z): return gr(rr(z,z,z*.23,.1,'branco',.02),em(plano([DB],z,'cinza',.03),0,-.06),em(plano(DS,z,'tinta',.04),0,-.085))
# ---------------- cenas: (inicio, escuro?, monta) ; monta devolve f(t absoluto) -> extras
def K(i): return P[i][0]          # instante da palavra i
def flut(t,a=1): return dict(z=.05*S(t*1.7)*a,ry=1.6*S(t*1.2)*a,rz=9*S(t*1.05)*a)
def c0():
    r=relogio(); t3,t10=K(4),K(7)
    def f(t):
        e=eo((t+.6)/1.2); k=sv((t-t3)/(t10-t3+.12)); q=flut(t); pos(r['o'],mi(.5,0,e),mi(-3,0,e),mi(-.4,-.02,e)+q['z'],1.12+.05*math.exp(-((t-t10-.1)/.1)**2),0,mi(-16,-3,e)+q['ry'],mi(48,-8,e)+q['rz']+(3*S(t*60) if t10<t<t10+.35 else 0)); hora(r,mi(3,10,k)); a=sv((t-t10)/.15)
        r['d10'].scale=(max(.001,a),)*3; r['n10'].data.materials[0]=MT['papel' if a>.5 else 'tinta']; bs('tres')['Base Color'].default_value=(.012+.6*k,)*3+(1,)
        return dict(blur=12*(1-sv((t+.62)/.8)),sw=(t-.6)/1.2)
    return f
def c1():
    L=[carta('papel' if i%2 else 'papel2') for i in range(6)]; e=carta('grafite',sel='branco'); ts=K(8); a=K(10)
    def f(t):
        for i,o in enumerate(L):
            k=eo((t-ts+.34-i*.07)/.3); pos(o,[.1,-.12,.06,-.08,.12,-.02][i],-i*.09+.2*S(t*1.1),mi(3.4,-1.15+i*.3,k)+.02*S(t*1.7+i),1.0,-52,[3,-5,4,-3,6,-4][i]+S(t),2*S(t*1.1))
        k=sv((t-a+.1)/.95); pos(e,mi(3.6,.42,k),.3-.0*k-.35*(1-k),mi(-.2,-.98,k),1.0,mi(-20,-52,k),mi(-24,-13,k),0); return dict(sh=(540,1010,470,56),sw=(t-ts-.8)/1.1)
    return f
def c2():
    o=fone(); cu=em(rr(.035,.26,.01,.01,'luz2',0),-.62,-.15,-1.52); cx=em(rr(1.66,.44,.2,.012,'grafite',.004),0,-.14,-1.52); q=em(tx('?',1.5,'luz',.05),0,-.2,.2); 
    for x in (cu,cx,q): x.parent=o
    t0,t1=K(18),K(26)
    def f(t):
        e=eo((t-t0+.35)/1.0); w=flut(t-t0,1); pos(o,0,mi(4,0,e),w['z'],1.04,2,mi(12,-4,e)+w['ry'],mi(-60,-20,e)+(t-t0)*5+w['rz']*.5); cu.scale=(1 if (t*2)%1<.55 else .001,1,1); k=sv((t-K(23))/.3)*(1-sv((t-K(28))/.35)); q.scale=(max(.001,k),)*3; return dict(blur=14*(1-e),sw=(t-t0-1)/1.3,glow=.12)
    return f
def c3():
    o=fone(); lg=em(logo(1.05),0,-.24,.78); lg.parent=o; ld=em(duet(1.2),0,-.24,-.68); ld.parent=o; b=balao(1.9,.95); tt=[em(rr(w,.13,.06,.03,'tinta',.008),(w-1.4)/2,-.08,z) for w,z in ((1.4,.18),(.95,-.12))]
    for x in tt: x.parent=b
    pt_=em(cil(.2,.06,'preto',.015),.92,-.05,.45); pt_.parent=b; t0,ch=K(31),K(38)
    def f(t):
        e=eo((t-t0+.35)/.9); w=flut(t-t0,.8); v=S(t*70)*cl((t-ch+.05)/.1)*(1-sv((t-ch-.45)/.2)); pos(o,-.35+.03*v,0,w['z'],1.0,0,mi(200,-5,e)*0-5+1.5*v,mi(-170,14,e)+w['rz']); u=(eb((t-K(32)+.05)/.4) if t>K(32)-.05 else 0)*(1-sv((t-ch+.2)/.2)); lg.scale=(max(.001,u),)*3; u=eb((t-K(33)+.05)/.4) if t>K(33)-.05 else 0; ld.scale=(max(.001,u),)*3; k=eb((t-ch)/.4) if t>ch else 0; pos(b,mi(.2,.75,cl(k)),-1.1,.95+.05*S(t*2),.98*k,0,-3,-10+3*S(t)); return dict(sh=(500,1205,300,34),sw=(t-t0-.9)/1.2)
    return f
def c4():
    o=fone(); e=carta(); a=agenda(); t0,te,ta=K(40),K(43),K(46)
    def f(t):
        w=flut(t-t0,.7); hit=sum(math.exp(-((t-x-.42)/.07)**2) for x in (te,ta)); pos(o,-.55,.1,w['z'],.98+.03*hit,0,-4,15+w['rz']*.6)
        for ob,tx_,z,s in ((e,te,.75,.85),(a,ta,-.65,.8)):
            i=eb((t-tx_+.4)/.36); k=sv((t-tx_-.12)/.34); pos(ob,mi(1.35,-.45,k),mi(-.9,-.15,k),z*(1-.6*k)+.04*S(t*3),max(0,i)*s*(1-.93*k) if k<1 else 0,0,mi(8,0,k),mi(-24,60,k))
        return dict(glow=.12,sw=(t-t0-.9)/1.0)
    return f
def c5():
    o=fone(); s=bola(.95,'luz2'); r=[em(rr(1.62,2.5,.16,.02,'tela',.006),0,-.15,-.1),em(rr(.9,.17,.07,.012,'tinta',0),-.24,-.166,.85)]+[em(rr(w_,.1,.05,.012,'cinza',0),(w_-1.3)/2,-.166,z) for w_,z in ((1.3,.45),(1.05,.2),(1.2,-.05),(1.3,-.5),(.8,-.75))]; g=gr(*r); g.parent=o; t0,tr=K(47),K(53)
    def f(t):
        w=flut(t-t0,.8); e=eo((t-t0+.3)/.8); pos(o,0,0,w['z'],1.0,0,-4,mi(60,-16,e)+w['rz']); u=eo((t-t0-.05)/1.2); pos(s,.95,2.2,mi(-1.6,1.72,u),1); k=eb((t-tr+.05)/.4) if t>tr-.05 else 0; g.location=(0,mi(-1.2,0,cl(k)),0); g.scale=(max(.001,k),)*3; return dict(sh=(540,1205,300,34),sw=(t-t0-1.2)/1.2)
    return f
def c6():
    o=fone(); l=em(bola(.07,'luz2'),.6,-.15,1.55); l.parent=o; te=em(rr(1.7,3.4,.2,.01,'tela',0),0,-.136); te.parent=o; t0,ff=K(59),K(62)
    def f(t):
        w=flut(t-t0,.9); pos(o,0,0,w['z'],1.04,0,-4,20-(t-t0)*14+w['rz']*.4); k=1-sv((t-ff)/.35); te.scale=(1,1,max(.001,k)); te.hide_render=k<.01; bs('luz2')['Emission Strength'].default_value=2+3*abs(S(t*4)); return dict(glow=.14,led=(l,sv((t-ff)/.3)),sw=(t-t0-.6)/1.0)
    return f
def bar(dk,t0,ini,fech):
    o,b,l=cancela(); e=carta(); dk or l.data.materials.__setitem__(0,MT['cromo'])
    def f(t):
        w=.03*S(t*1.7); u=sv((t-ini)/.6) if ini else 1; z=1.0 if not dk else 1.22; g=.12*S(cl((t-(ini or 0)-.55)/.4)*math.pi*3)*(1 if ini else 0)
        k=eo((t-t0+.35)/.8); pos(o,1.55 if not dk else mi(3,1.7,k),0,-.35+w,z,0,0,-14+3*S(t)); b.rotation_euler=(0,0,0); pos(e,mi(-3.8,-.35,u)+g,1.0,.75+.05*S(t*2.1),1.02*z*.95,0,-3+8*g,12+5*S(t*1.1)); bs('luz2')['Emission Strength'].default_value=1.2+3*abs(S(t*4)); return dict(sh=None if dk else (600,1055,410,34),glow=.12 if dk else 0,led=(l,1 if dk else 0),sw=(t-t0-1)/1.1)
    return f
def c7(): return bar(False,K(65),K(65)+.15,True)
def c8():
    f0=bar(True,K(72),None,True); q=balao(1.3,1.1); x=em(tx('?',.85,'tinta',.03),0,-.08,0); x.parent=q; tp=K(77)
    def f(t): r=f0(t); k=eb((t-tp)/.4) if t>tp else 0; pos(q,-.75,-.9,1.62+.05*S(t*2),1.0*k,0,-4,10+4*S(t)); return r
    return f
def c9():
    o,a=cadeado(); t0,tb,tp=K(84),K(87),K(92)
    def f(t):
        e=eo((t-t0+.35)/.9); w=flut(t-t0,.8); k=sv((t-tb+.05)/.22)*(1-sv((t-tp-.05)/.14)); pos(o,0,0,-.15+w['z']-.1*math.exp(-((t-tp-.2)/.07)**2),1.12,0,mi(20,0,e)+w['ry'],mi(-120,-22,e)+w['rz']); a.location=(0,0,.42*k); return dict(sh=(540,1145,330,40),sw=(t-t0-.8)/1.0)
    return f
def c10():
    r=relogio(); r['d10'].scale=(.001,)*3; t0,tm=K(93),K(95)
    def f(t):
        e=eo((t-t0+.35)/.9); w=flut(t-t0,1); al=sv((t-tm)/.1); hora(r,mi(6.2,7,sv((t-t0)/(tm-t0+.2)))); v=S(t*75)*al; pos(r['o'],.03*v,0,w['z']+.03*al*abs(S(t*40)),1.1,0,2.2*v,mi(-50,10,e)+w['rz']); r['mar'].rotation_euler=(0,.4*v,0); return dict(glow=.14,sw=(t-t0-.5)/1.0)
    return f
def c11():
    o=fone(); b=balao(1.74,1.62); em(b,0,-.2,.45,s=.96); b.parent=o; ls=['Sua consulta','mudou para as dez.','Deixei a resposta','pronta.','Posso mandar?']
    for i,s_ in enumerate(ls): x=em(tx(s_,.196,'tinta',.006,'Bold' if i in(1,4) else 'Regular','LEFT'),-.75,-.07,.54-i*.265); x.parent=b
    e=carta(); t0,ck=K(98),K(109)+.5
    def f(t):
        q=eo((t-t0+.35)/.9); w=flut(t-t0,.55); h=math.exp(-((t-ck)/.09)**2); pos(o,0,0,w['z']+.05,1.06*(1-.03*h),0,-3,mi(70,-9,q)+w['rz']); k=eb((t-t0-.02)/.42) if t>t0+.02 else 0; b.scale=(max(.001,.96*k),)*3
        v=(t-ck-.1)/.55; pos(e,mi(0,1.2,cl(v)),-1.0,mi(-.6,4.6,sv(v)*cl(v)) if v>0 else 0,mi(.2,.95,cl(v*3)) if 0<v<1 else 0,0,mi(0,18,cl(v)),-15); return dict(sh=(540,1215,300,30),clique=ck,sw=(t-t0-1.2)/1.2)
    return f
def c12():
    r=relogio(); t0=K(110); L=[carta('papel' if i%2 else 'papel2') for i in range(4)]
    def f(t):
        e=eo((t-t0+.35)/1.0); w=flut(t-t0,1); pos(r['o'],0,.4,.36+w['z'],.88,0,mi(15,-3,e)+w['ry'],mi(50,-10,e)+w['rz']); r['d10'].scale=(1,)*3; r['n10'].data.materials[0]=MT['papel']; hora(r,mi(10,11,sv((t-K(117))/.5)))
        for i,o in enumerate(L): pos(o,[-.9,.85,-.5,.6][i],-.7-i*.15,mi(-3,[-1.1,-1.2,-1.35,-1.37][i],eo((t-t0-.1-i*.08)/.4))+.03*S(t*1.6+i),.72,-25,[14,-12,-6,8][i],4*S(t+i))
        return dict(glow=.12,sw=(t-t0-1.0)/1.2)
    return f
# textos: (n de palavras em cada linha, linha fina, linha negrito)
T=[[('Sua consulta das três','passou para as dez.')],[('O e-mail avisou','ontem à noite,'),('e você','não viu.')],[('No chat, o Claude espera','você perguntar.'),('Só que você','não ia perguntar.')],[('O Claude Duet','é um aplicativo'),('que te chama','primeiro.')],[('Você conecta','o e-mail e a agenda,')],[('e toda manhã ele manda','um resumo'),('do que precisa','de você,')],[('mesmo com o','aplicativo fechado.')],[('Mas tem','um detalhe:'),('ele pode','entender errado.')],[('Por isso, foi feito para','te perguntar'),('antes de mandar','um e-mail.')],[('Já funciona','no Brasil,'),('mas só em','plano pago.')],[('Aí, de manhã,','chega isto:')],[('sua consulta mudou','para as dez.'),('Deixei a resposta','pronta.'),('Posso','mandar?')],[('Manda para quem só','descobre as coisas'),('depois','da hora.')]]
NOTA=['História de exemplo.','História de exemplo.','','Fonte: Central de Ajuda do Claude.','','','','','','Pro, Max, Ultra e Team, em 27/12/2026.','História de exemplo.','História de exemplo.','Claude Duet. Plano pago. Conecte e-mail e agenda.\nConfira o que for importante.']
MON=[c0,c1,c2,c3,c4,c5,c6,c7,c8,c9,c10,c11,c12]; ESC=[i%2==0 for i in range(13)]
BL=[]; i=0
for c in T:
    r=[]
    for a,b in c: na,nb=len(a.split()),len(b.split()); r.append((a,b,[p[0] for p in P[i:i+na]],[p[0] for p in P[i+na:i+na+nb]],P[i+na+nb-1][1])); i+=na+nb
    BL.append(r)
assert i==len(P),(i,len(P))
INI=[0]+[BL[k][0][2][0]-.08 for k in range(1,13)]+[TOT]
# ---------------- texto
def fonte(p,z): return ImageFont.truetype(FD+'InterDisplay-'+p+'.otf',z)
def larg(s,f,tr): return sum(f.getlength(c)+tr for c in s)-tr
def linha(s,p,z,mx,cor):
    while larg(s,fonte(p,z),-.035*z)>mx: z-=2
    f=fonte(p,z); tr=-.035*z; O=[]; x=0; sp=z*.24
    for w in s.split():
        tw=larg(w,f,tr); pad=int(z*.3); A,D=f.getmetrics(); im=Image.new('L',(int(tw)+2*pad,A+D+2*pad),0); d=ImageDraw.Draw(im); q=pad
        for c in w: d.text((q,pad),c,font=f,fill=255); q+=f.getlength(c)+tr
        m=np.array(im); O.append((m,cv2.GaussianBlur(m,(0,0),z*.09),x-pad,pad+A)); x+=tw+sp
    return dict(O=O,w=x-sp,cor=cor,z=z)
def poe(f,m,x,y,op,cor):
    h,w=m.shape; x,y=int(round(x)),int(round(y)); a,b=max(0,y),max(0,x); c,d=min(H,y+h),min(W,x+w)
    if c<=a or d<=b or op<=0: return
    k=m[a-y:c-y,b-x:d-x].astype(np.float32)*(op/255); f[a:c,b:d]=f[a:c,b:d]*(1-k)+cor*k
def escreve(f,L,base,t,ts,fim):
    for (m,bl,x,b),t0 in zip(L['O'],ts):
        k=eo((t-t0+.06)/.32); op=min(1,k*1.4); dy=46*(1-k); bo=k<.55
        if fim is not None: e=sv((t-fim)/.18); op*=1-e; dy-=34*e; bo=bo or e>.35
        poe(f,bl if bo else m,540-L['w']/2+x,base-b+dy,op,L['cor'])
def risco(f,cx,y,w,k,cor,th=7):
    if k<=0: return
    p=[(cx-w/2+w*u/40,y+9*S(u/40*3.1)-6*u/40+3*S(u/40*17)) for u in range(int(40*k)+1)]
    if len(p)>1: cv2.polylines(f,[np.int32(np.array(p)*16)],False,cor,th,cv2.LINE_AA,4)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); _r=np.sqrt(((xx-W/2)/(W*.75))**2+((yy-H*.42)/(H*.62))**2); FU={True:np.clip(44-44*_r**1.25,7,255),False:np.clip(250-34*_r**1.6,200,255)}; DG=xx*.94+yy*.34
_g=np.random.default_rng(5); GR=[_g.normal(0,1,(H,W)).astype(np.float32)*2.2 for _ in range(3)]
# ---------------- desenho
_c={}
def prepara(i):
    if _c.get('i')==i: return _c['f']
    bpy.ops.wm.read_factory_settings(use_empty=True); FT.clear(); mats(); sc=bpy.context.scene; r=sc.render; r.engine='CYCLES'; r.resolution_x,r.resolution_y=W,H; r.resolution_percentage=100; r.film_transparent=True; r.image_settings.file_format='PNG'; r.image_settings.color_mode='RGBA'; r.use_persistent_data=True
    cy=sc.cycles; cy.samples=64; cy.use_denoising=True; cy.max_bounces=6; sc.view_settings.view_transform='Standard'; pf=bpy.context.preferences.addons['cycles'].preferences
    for tp in ('OPTIX','CUDA'):
        try:
            pf.compute_device_type=tp; pf.get_devices()
            if any(d.type==tp for d in pf.devices):
                for d in pf.devices: d.use=d.type==tp
                cy.device='GPU'; cy.denoiser='OPTIX' if tp=='OPTIX' else 'OPENIMAGEDENOISE'; print('GPU',tp); break
        except Exception as e: print(tp,e)
    ca=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',ca); sc.collection.objects.link(o); sc.camera=o; ca.sensor_fit='HORIZONTAL'; ca.lens=80; o.location=(0,-12,0); o.rotation_euler=(math.pi/2,0,0); ca.shift_y=-190/W   # z=0 cai em y=770
    wd=bpy.data.worlds.new('w'); sc.world=wd; wd.use_nodes=True; bg=next(n for n in wd.node_tree.nodes if n.type=='BACKGROUND'); D=ESC[i]; bg.inputs[0].default_value=(1,1,1,1); bg.inputs[1].default_value=.07 if D else .5
    def luz(x,y,z,w,h,p):
        l=bpy.data.lights.new('l','AREA'); l.shape='RECTANGLE'; l.size,l.size_y=w,h; l.energy=p; q=bpy.data.objects.new('l',l); sc.collection.objects.link(q); q.location=(x,y,z); import mathutils; q.rotation_euler=(mathutils.Vector((0,0,0))-q.location).to_track_quat('-Z','Y').to_euler()
    k=1 if D else .8; luz(-5,-6,6,4,4,520*k); luz(5.5,-1.5,1.5,1,7,420*k); luz(-5.5,1.5,0,.8,7,300*k); luz(0,-7,-5,6,2,90*k); luz(0,4,6,6,1.5,300*k)
    _c.update(i=i,f=MON[i](),tx=[(linha(a,'Bold' if (i,j)==(3,0) else 'Regular',128 if (i,j)==(3,0) else 78,900,245 if D else 17),linha(b,'Regular' if (i,j)==(3,0) else 'Bold',78 if (i,j)==(3,0) else 128,920,245 if D else 17)) for j,(a,b,*_) in enumerate(BL[i])]); return _c['f']
def cena(i,t,limpo=False):
    f3=prepara(i); D=ESC[i]; x=f3(t); sc=bpy.context.scene; sc.render.filepath='/tmp/q.png'; bpy.ops.render.render(write_still=True); q=cv2.imread('/tmp/q.png',cv2.IMREAD_UNCHANGED).astype(np.float32); a=q[...,3]/255; c=(q[...,0]*.114+q[...,1]*.587+q[...,2]*.299)*a
    if x.get('blur',0)>.6: a=cv2.GaussianBlur(a,(0,0),x['blur']); c=cv2.GaussianBlur(c,(0,0),x['blur'])
    f=FU[D].copy()
    if x.get('sh'):
        X,Y,rx,ry=x['sh']; m=np.zeros((H//4,W//4),np.float32); cv2.ellipse(m,(X//4,Y//4),(rx//4,ry//4),0,0,360,1,-1,cv2.LINE_AA); f*=1-.42*cv2.resize(cv2.GaussianBlur(m,(0,0),9),(W,H))
    if x.get('glow'): f+=x['glow']*255*cv2.resize(cv2.GaussianBlur(cv2.resize(a,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),26),(W,H))
    s=x.get('sw')
    if s is not None and 0<s<1: c=c+np.exp(-((DG-mi(-300,2000,s))/130)**2)*(60 if D else 45)*a
    f=f*(1-a)+c; l=x.get('led')
    if l and l[1]>0:
        from bpy_extras.object_utils import world_to_camera_view as wc; bpy.context.view_layer.update(); v=wc(sc,sc.camera,l[0].matrix_world.translation); m=np.zeros((H//4,W//4),np.float32); cv2.circle(m,(int(v.x*W/4),int((1-v.y)*H/4)),14,1,-1,cv2.LINE_AA); f+=l[1]*(90+90*abs(S(t*4)))*cv2.resize(cv2.GaussianBlur(m,(0,0),16),(W,H))
    f=np.clip(f,0,255)
    if limpo:                                  # capa
        for s,p,z,y in (('Mudaram sua consulta.','Regular',100,1360),('Quem te avisou?','Bold',150,1510)): L=linha(s,p,z,900,245 if D else 17); [poe(f,m,540-L['w']/2+u,y-b,1,L['cor']) for m,_,u,b in L['O']]
        return f
    B=BL[i]; I=17 if not D else 245
    for j,((L1,L2),(sa,sb,ta,tb,fi)) in enumerate(zip(_c['tx'],B)):
        fim=B[j+1][2][0]-.24 if j+1<len(B) else None; escreve(f,L1,1318,t,ta,fim); escreve(f,L2,1318+30+.8*L2['z'],t,tb,fim); v=cl(1-(t-fim)/.1) if fim is not None else 1; y=1318+30+.8*L2['z']
        if (i,j) in ((9,1),) and v>0: risco(f,540,y+38,L2['w']*.8,eo((t-tb[-1]-.15)/.35)*(1 if v==1 else 0),I)
        if (i,j)==(2,1): risco(f,540,y-.3*L2['z'],L2['w']*1.04,eo((t-tb[-1]-.1)/.3),I,10)
    if NOTA[i]:
        for k,s in enumerate(NOTA[i].split('\n')): L=linha(s,'Regular',38,960,150 if D else 105); [poe(f,m,540-L['w']/2+u,1548+k*50-b+0,sv((t-INI[i]-.3)/.3),L['cor']) for m,_,u,b in L['O']]
    if i==12:
        u=sv((t-INI[12]-.35)/.35); m=np.zeros((160,160),np.uint8); cv2.fillPoly(m,[np.int32((np.array(LOGO)*[118,-118]+80)*16)],255,cv2.LINE_AA,4); poe(f,m,362,165-20*(1-u),u,245); ai=lambda cs:[np.int32((np.array(c)*[118,-118]+80)*16) for c in cs]
        for cs,cor in (([[(-.27,.5),(.27,.5),(.38,.485),(.455,.43),(.49,.35),(.5,.27),(.5,-.27),(.49,-.35),(.455,-.43),(.38,-.485),(.27,-.5),(-.27,-.5),(-.38,-.485),(-.455,-.43),(-.49,-.35),(-.5,-.27),(-.5,.27),(-.49,.35),(-.455,.43),(-.38,.485)]],245),([DB],150),(DS,17)):
            m=np.zeros((160,160),np.uint8); cv2.fillPoly(m,ai(cs),255,cv2.LINE_AA,4); poe(f,m,558,165-20*(1-u),u,cor)
        m=np.full((84,2),255,np.uint8); poe(f,m,539,203-20*(1-u),u*.6,150)
    if 'clique' in x:
        ck=x['clique']; k=eb((t-ck+.62)/.32) if t>ck-.62 else 0
        if k>0:
            k*=1-.09*math.exp(-((t-ck)/.08)**2); w,h=int(330*k),int(118*k); im=Image.fromarray(np.uint8(f)); d=ImageDraw.Draw(im); y0=1160; d.rounded_rectangle((540-w/2,y0-h/2,540+w/2,y0+h/2),h/2,fill=20); d.text((540,y0),'Pode',font=fonte('SemiBold',max(8,int(60*k))),fill=245,anchor='mm'); f=np.array(im).astype(np.float32)
            if t>ck: u=eo((t-ck)/.5); o_=f.copy(); cv2.ellipse(o_,(540,y0),(int(165+130*u),int(59+60*u)),0,0,360,20,3,cv2.LINE_AA); f=f*(.4+.6*u)+o_*(.6-.6*u)
        u=eo((t-ck+.55)/.5)
        if t>ck-.55: q=np.array([[0,0],[0,62],[16,48],[27,74],[39,69],[28,43],[50,43]],np.float64)*1.25+np.array([mi(1150,620,u),mi(1700,1172,u)]); cv2.fillPoly(f,[np.int32(q*16)],20,cv2.LINE_AA,4); cv2.polylines(f,[np.int32(q*16)],True,250,5,cv2.LINE_AA,4)
    return f
def qual(t): return max(k for k in range(13) if t>=INI[k]-1e-6)
def quadro(n,limpo=False):
    t=n/FPS; i=qual(t); f=cena(i,t,limpo); k=(t-INI[i])/.4
    if i and k<1 and not limpo:                 # abre em circulo por cima da cena anterior
        if _c.get('an')!=(i,): _c['pv']=(i,None); _c['an']=(i,)
        if _c['pv'][1] is None: _c['pv']=(i,cena(i-1,INI[i]-1/FPS)); prepara(i)
        m=np.zeros((H//4,W//4),np.float32); cv2.circle(m,(135,192),int(sv(k)*2300/4),1,-1,cv2.LINE_AA); m=cv2.resize(cv2.GaussianBlur(m,(0,0),2),(W,H)); f=_c['pv'][1]*(1-m)+f*m
    f=np.clip(f+GR[n%3],0,255).astype(np.uint8); return cv2.imencode('.png',f)[1].tobytes()
