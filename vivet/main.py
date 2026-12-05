
import pygame, sys, math, random
pygame.init()
W, H = 1100, 700
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("VIVET - 5 CENT GAME MERCH")
clock = pygame.time.Clock()

BG=(14,12,20); GREY=(120,120,130); WHITE=(240,240,245); PURPLE=(150,80,220); DPURPLE=(60,30,100); GOLD=(250,210,90)

_fonts = {}
_cache = {}
def dot_text(txt, px=2, color=WHITE, dot=3, gap=1):
    """Render text as a dotted pixel font (like the 5 Cent Game specimen)."""
    key=(txt,px,color,dot)
    if key in _cache: return _cache[key]
    f=_fonts.get(px)
    if not f:
        f=pygame.font.Font(None, px*8); _fonts[px]=f
    base=f.render(txt, False, (255,255,255))
    bw,bh=base.get_size()
    step=dot+gap
    surf=pygame.Surface(((bw//2+1)*step,(bh//2+1)*step),pygame.SRCALPHA)
    for y in range(0,bh,2):
        for x in range(0,bw,2):
            if base.get_at((x,y))[0]>128:
                pygame.draw.circle(surf,color,(x//2*step+dot//2,y//2*step+dot//2),max(1,dot//2+ (1 if dot>3 else 0)))
    _cache[key]=surf
    return surf

def draw_text(txt,pos,px=2,color=WHITE,dot=3,center=False):
    s=dot_text(txt,px,color,dot)
    r=s.get_rect()
    if center: r.center=pos
    else: r.topleft=pos
    screen.blit(s,r); return r

ASCII_FONT=pygame.font.SysFont("couriernew,dejavusansmono,monospace",14,bold=True)
def ascii_block(lines,pos,color=WHITE,center=False,font=ASCII_FONT):
    lh=font.get_linesize()
    maxw=max(font.size(l)[0] for l in lines)
    x,y=pos
    if center: x-=maxw//2
    for i,l in enumerate(lines):
        screen.blit(font.render(l,True,color),(x,y+i*lh))

MODEL=[
"      .-~~~~-.      ",
"     / ,====, \\     ",
"    | ( o  - ) |    ",
"    |/|  __  |\\|    ",
"   //|\\_.__._/|\\\\   ",
"  // |::|##|::| \\\\  ",
"  || |::|##|::| ||  ",
"  \\\\ |::|##|::| //  ",
"   \\\\|::|##|::|//   ",
"    ''|  ||  |''    ",
"      |  ||  |      ",
"      |  ||  |      ",
"   ===+==++==+===   ",
"      ||    ||      ",
"      ||    ||      ",
"     _||_  _||_     ",
]
JACKET=[
"  _/\\______/\\_  ",
" /  |::::::|  \\ ",
"/ / |::VV::| \\ \\",
"| |  |::  ::|  | |",
"| |  |::  ::|  | |",
"|_|  |______|  |_|",
]
JACKET=[
"   __/\\____/\\__   ",
"  / /|:::##:::|\\ \\  ",
" / / |:::##:::| \\ \\ ",
"|  | |:::##:::| |  |",
"|  | |:::##:::| |  |",
"|__|_|_________|_|__|",
]
PANTS=[
" _________ ",
"|#########|",
"|##|   |##|",
"|##|   |##|",
"|##|   |##|",
"|##|   |##|",
"|__|   |__|",
]
TEE=[
" /\\_____/\\ ",
"/ |     | \\",
"\\_|VIVET|_/",
"  |     |  ",
"  |_____|  ",
]
CAP=[
"   ______   ",
"  /      \\  ",
" |  VVV   | ",
" '--------'=====",
]
STOOL=[
"  .--------.  ",
"  '--------'  ",
"     ||||     ",
"     ||||     ",
"    _/||\\_    ",
"   /_/  \\_\\   ",
]
ITEMS=[
{"name":"PURPLE JACKET","price":85,"art":JACKET,"rar":"EPIC"},
{"name":"BLACK PANTS","price":55,"art":PANTS,"rar":"RARE"},
{"name":"VIVET TEE","price":30,"art":TEE,"rar":"COMMON"},
{"name":"CHROME CAP","price":25,"art":CAP,"rar":"RARE"},
]
RCOL={"COMMON":GREY,"RARE":(80,160,255),"EPIC":PURPLE}

page="HOME"; sel=0; cart=[]; coins=200; msg=""; msgt=0; t=0
buttons=[]

def btn(label,rect,action,active=False):
    r=pygame.Rect(rect)
    mouse=pygame.mouse.get_pos()
    hov=r.collidepoint(mouse)
    col=GOLD if (hov or active) else WHITE
    pygame.draw.rect(screen,DPURPLE if hov else (24,20,36),r)
    pygame.draw.rect(screen,col,r,2)
    draw_text(("> " if hov else "")+label,r.center,2,col,3,center=True)
    buttons.append((r,action))

def bars():
    pygame.draw.rect(screen,(24,20,36),(0,0,W,60))
    pygame.draw.line(screen,PURPLE,(0,60),(W,60),2)
    draw_text("VIVET",(20,14),3,WHITE,4)
    draw_text("COINS "+str(coins),(760,14),2,GOLD,3)
    draw_text("CART "+str(len(cart)),(930,14),2,WHITE,3)
    for i,(n,p) in enumerate([("HOME","HOME"),("SHOP","SHOP"),("CART","CART"),("ABOUT","ABOUT")]):
        btn(n,(200+i*130,10,120,40),p,page==p)

def bg():
    screen.fill(BG)
    for i in range(0,W,40):
        for j in range(0,H,40):
            if (i+j)//40%2==0: pygame.draw.circle(screen,(26,22,38),(i,j),2)
    random.seed(1)
    for _ in range(40):
        x=random.randint(0,W); y=(random.randint(0,H)+t//2)%H
        pygame.draw.circle(screen,(40,30,60),(x,y),3)

def home():
    draw_text("VIVET",(W//2,150),8,WHITE,6,center=True)
    draw_text("5 CENT MERCH GAME",(W//2,235),2,PURPLE,3,center=True)
    ascii_block(MODEL,(W//2,265+int(math.sin(t/20)*3)),WHITE,True)
    ascii_block(STOOL,(W//2,265+16*16+0),GREY,True)
    btn("PRESS START",(W//2-130,600,260,50),"SHOP",True)
    ascii_block(JACKET,(80,300),PURPLE)
    ascii_block(PANTS,(880,300),GREY)
    if (t//30)%2==0: draw_text("INSERT COIN",(W//2,580),1,GOLD,3,center=True)

def shop():
    draw_text("SELECT ITEM",(30,80),3,WHITE,4)
    for i,it in enumerate(ITEMS):
        x=30+i*265; r=pygame.Rect(x,150,245,400)
        hov=r.collidepoint(pygame.mouse.get_pos()) or sel==i
        pygame.draw.rect(screen,(24,20,36),r); pygame.draw.rect(screen,GOLD if hov else GREY,r,3)
        draw_text(it["name"],(r.centerx,r.y+30),2,WHITE,3,center=True)
        draw_text(it["rar"],(r.centerx,r.y+65),1,RCOL[it["rar"]],3,center=True)
        ascii_block(it["art"],(r.centerx,r.y+120),RCOL[it["rar"]] if it["rar"]!="COMMON" else WHITE,True)
        draw_text(str(it["price"])+" COINS",(r.centerx,r.y+290),2,GOLD,3,center=True)
        btn("BUY",(r.x+50,r.y+330,145,45),("BUY",i))
        buttons.append((r,("SEL",i)))
    draw_text("A/D: SELECT   ENTER: BUY   ESC: HOME",(30,590),1,GREY,3)

def cartp():
    draw_text("INVENTORY",(30,80),3,WHITE,4)
    total=0
    if not cart: draw_text("EMPTY...",(30,160),2,GREY,3)
    for i,it in enumerate(cart):
        draw_text(f"{i+1}. {it['name']}",(40,150+i*40),2,WHITE,3)
        draw_text(f"{it['price']}",(560,150+i*40),2,GOLD,3)
        total+=it["price"]
    draw_text("TOTAL "+str(total),(40,560),3,GOLD,4)
    btn("CHECKOUT",(700,540,240,60),"CHECK",True)
    btn("CLEAR",(700,470,240,50),"CLEAR")

def about():
    draw_text("ABOUT",(30,80),3,WHITE,4)
    ascii_block(MODEL,(250,200),WHITE,True)
    for i,l in enumerate(["VIVET MERCH DROP 01","MINIMAL. DARK. PURPLE.","CHROME STOOL EDITION.","LIMITED STOCK.","","MOCKUP ONLY - NOT A REAL STORE."]):
        draw_text(l,(500,170+i*45),2,WHITE if l else GREY,3)

def act(a):
    global page,sel,coins,msg,msgt,cart
    if isinstance(a,str):
        if a in("HOME","SHOP","CART","ABOUT"): page=a
        elif a=="CLEAR":
            coins+=sum(i["price"] for i in cart); cart=[]
        elif a=="CHECK":
            msg="ORDER PLACED! (MOCKUP)" if cart else "CART EMPTY"; msgt=120
            if cart: cart=[]
    else:
        k,i=a
        if k=="SEL": sel=i
        else:
            if coins>=ITEMS[i]["price"]:
                coins-=ITEMS[i]["price"]; cart.append(ITEMS[i]); msg="ADDED "+ITEMS[i]["name"]
            else: msg="NOT ENOUGH COINS"
            msgt=90

def main(frames=None):
    global t,sel,msgt,page
    n=0
    while True:
        for e in pygame.event.get():
            if e.type==pygame.QUIT: pygame.quit(); sys.exit()
            if e.type==pygame.MOUSEBUTTONDOWN and e.button==1:
                for r,a in reversed(buttons):
                    if r.collidepoint(e.pos): act(a); break
            if e.type==pygame.KEYDOWN:
                if e.key==pygame.K_ESCAPE: page="HOME"
                if page=="SHOP":
                    if e.key in(pygame.K_d,pygame.K_RIGHT): sel=(sel+1)%4
                    if e.key in(pygame.K_a,pygame.K_LEFT): sel=(sel-1)%4
                    if e.key==pygame.K_RETURN: act(("BUY",sel))
        buttons.clear(); bg(); bars()
        {"HOME":home,"SHOP":shop,"CART":cartp,"ABOUT":about}[page]()
        if msgt>0:
            msgt-=1; draw_text(msg,(W//2,665),2,GOLD,3,center=True)
        pygame.display.flip(); clock.tick(60); t+=1; n+=1
        if frames and n>=frames: return

if __name__=="__main__":
    main()
