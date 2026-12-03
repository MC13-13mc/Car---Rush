import pygame, random, sys, os, json, math

pygame.init()
# Initialize audio separately so the game can still run if a device has no audio support.
AUDIO_OK = True
try:
    pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)
except Exception:
    AUDIO_OK = False

W, H = 480, 800
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("CAR RUSH - Endless Audio Edition")
clock = pygame.time.Clock()

WHITE=(250,250,245); BLACK=(22,25,32); ROAD=(62,69,84)
GRASS=(62,165,67); YELLOW=(255,205,35)
BLUE=(35,130,245); GREEN=(25,165,80)
FONT=pygame.font.SysFont("arial",23,bold=True)
SMALL=pygame.font.SysFont("arial",17,bold=True)
BIG=pygame.font.SysFont("arial",44,bold=True)
COLORS=[(235,55,55),(35,130,245),(255,190,25),(30,32,40),(170,45,210)]
player_color=COLORS[0]

BASE_DIR=os.path.dirname(os.path.abspath(__file__))
SAVE_FILE=os.path.join(BASE_DIR,"car_rush_save.json")
ASSET_DIR=os.path.join(BASE_DIR,"assets")

def load_best():
    try:
        with open(SAVE_FILE,"r",encoding="utf-8") as f:
            return max(0,int(json.load(f).get("high_score",0)))
    except (OSError,ValueError,TypeError,json.JSONDecodeError):
        return 0

high_score=load_best()

def save_best(value):
    global high_score
    if value>high_score:
        high_score=int(value)
        try:
            with open(SAVE_FILE,"w",encoding="utf-8") as f:
                json.dump({"high_score":high_score},f)
        except OSError:
            pass

# Load the included sound files. Missing files/audio devices won't crash the game.
sounds={}
music_loaded=False
if AUDIO_OK:
    for name in ("coin","crash","button"):
        try:
            sounds[name]=pygame.mixer.Sound(os.path.join(ASSET_DIR,name+".wav"))
        except Exception:
            pass
    try:
        pygame.mixer.music.load(os.path.join(ASSET_DIR,"background_music.wav"))
        pygame.mixer.music.set_volume(0.30)
        music_loaded=True
    except Exception:
        music_loaded=False

def play_sound(name):
    snd=sounds.get(name)
    if snd:
        try: snd.play()
        except Exception: pass

def music_play():
    if music_loaded:
        try:
            if not pygame.mixer.music.get_busy():
                pygame.mixer.music.play(-1)
        except Exception: pass

def music_pause():
    if music_loaded:
        try: pygame.mixer.music.pause()
        except Exception: pass

def music_resume():
    if music_loaded:
        try: pygame.mixer.music.unpause()
        except Exception: pass

def txt(s,font,col,x,y):
    im=font.render(str(s),True,col)
    r=im.get_rect(center=(int(x),int(y)))
    screen.blit(im,r)

def panel(rect,col=(15,25,42),border=(220,230,240),width=2):
    pygame.draw.rect(screen,col,rect,border_radius=14)
    pygame.draw.rect(screen,border,rect,width,border_radius=14)

def button(s,rect,col,small=False):
    # Accept a Rect or an (x,y,w,h) tuple, avoiding the earlier tuple.move() crash.
    rect=pygame.Rect(rect)
    shadow=rect.move(0,5)
    pygame.draw.rect(screen,(12,20,32),shadow,border_radius=15)
    pygame.draw.rect(screen,col,rect,border_radius=15)
    hi=tuple(min(255,c+45) for c in col)
    pygame.draw.rect(screen,hi,(rect.x+4,rect.y+4,rect.w-8,max(7,rect.h//4)),border_radius=10)
    pygame.draw.rect(screen,(235,240,250),rect,2,border_radius=15)
    txt(s,SMALL if small else FONT,WHITE,rect.centerx,rect.centery+2)

def car(x,y,color,scale=1,player=False):
    w,h=int(48*scale),int(82*scale); x=int(x); y=int(y)
    r=pygame.Rect(x-w//2,y-h//2,w,h)
    pygame.draw.rect(screen,BLACK,r.inflate(5,5),border_radius=12)
    pygame.draw.rect(screen,color,r,border_radius=11)
    hi=tuple(min(255,c+35) for c in color)
    pygame.draw.rect(screen,hi,(r.x+6,r.y+6,w-12,17),border_radius=6)
    pygame.draw.rect(screen,(25,42,58),(r.x+7,r.y+27,w-14,28),border_radius=6)
    pygame.draw.rect(screen,(105,175,210),(r.x+10,r.y+30,w-20,10),border_radius=4)
    for yy in (r.y+8,r.bottom-15):
        pygame.draw.rect(screen,(255,245,160),(r.x+4,yy,6,7),border_radius=2)
        pygame.draw.rect(screen,(255,245,160),(r.right-10,yy,6,7),border_radius=2)
    for yy in (r.y+18,r.bottom-29):
        pygame.draw.rect(screen,BLACK,(r.x-4,yy,6,15),border_radius=2)
        pygame.draw.rect(screen,BLACK,(r.right-2,yy,6,15),border_radius=2)
    if player:
        pygame.draw.line(screen,WHITE,(x,r.y+5),(x,r.y+18),3)

def coin(x,y):
    pygame.draw.circle(screen,(145,85,0),(int(x),int(y)),14)
    pygame.draw.circle(screen,YELLOW,(int(x),int(y)),11)
    txt("$",SMALL,(145,85,0),x,y)

def road(offset):
    screen.fill(GRASS)
    for yy in range(-40,H+60,95):
        y=(yy+int(offset*.45))%(H+100)-50
        pygame.draw.circle(screen,(35,135,48),(22,y),16)
        pygame.draw.circle(screen,(35,135,48),(W-22,y+35),16)
    pygame.draw.rect(screen,ROAD,(55,0,370,H))
    pygame.draw.rect(screen,(235,235,225),(51,0,5,H))
    pygame.draw.rect(screen,(235,235,225),(425,0,5,H))
    for x in (178,302):
        for yy in range(-80,H+80,115):
            y=(yy+int(offset))%(H+115)-55
            pygame.draw.rect(screen,WHITE,(x-3,y,6,48),border_radius=3)

# Same four-button touch layout as the Android version:
# left/right at bottom-left; up/down at bottom-right; pause at top-right.
left_btn=pygame.Rect(20,H-112,92,82)
right_btn=pygame.Rect(122,H-112,92,82)
up_btn=pygame.Rect(W-214,H-112,92,82)
down_btn=pygame.Rect(W-112,H-112,92,82)
pause_btn=pygame.Rect(W-88,15,70,54)

def draw_controls():
    button("◀",left_btn,(35,92,155))
    button("▶",right_btn,(35,92,155))
    button("▲",up_btn,(35,92,155))
    button("▼",down_btn,(35,92,155))
    button("Ⅱ",pause_btn,(35,92,155),True)

def fresh():
    return dict(px=240.,py=600.,traffic=[],coins=[],score=0,coins_total=0,
                health=3,spawn=0.,coin_spawn=0.,offset=0.,elapsed=0.)

game=fresh()
state="menu"
running=True
touches={}

def start_game():
    global game,state
    game=fresh()
    state="play"
    music_resume()
    music_play()
    play_sound("button")

def go_to_pause():
    global state
    state="paused"
    music_pause()
    play_sound("button")

def finish_game():
    save_best(game["score"])
    music_pause()
    play_sound("crash")

def tapped_button(p,rect):
    return rect.collidepoint(p)

while running:
    dt=min(clock.tick(45)/1000.0,0.04)
    tapped=[]
    for e in pygame.event.get():
        if e.type==pygame.QUIT:
            running=False
        elif e.type in (pygame.FINGERDOWN,pygame.FINGERMOTION):
            p=(int(e.x*W),int(e.y*H))
            touches[e.finger_id]=p
            if e.type==pygame.FINGERDOWN: tapped.append(p)
        elif e.type==pygame.FINGERUP:
            touches.pop(e.finger_id,None)
        elif e.type==pygame.MOUSEBUTTONDOWN:
            tapped.append(e.pos)
        elif e.type==pygame.KEYDOWN:
            if e.key==pygame.K_ESCAPE:
                if state=="play": go_to_pause()
                elif state=="paused":
                    state="play"; music_resume()
                else: state="menu"
            elif state=="menu" and e.key in (pygame.K_RETURN,pygame.K_SPACE):
                start_game()
            elif state=="paused" and e.key==pygame.K_RETURN:
                state="play"; music_resume()
            elif state=="over" and e.key==pygame.K_RETURN:
                start_game()

    for p in tapped:
        if state=="menu":
            if pygame.Rect(65,490,350,76).collidepoint(p): start_game()
        elif state=="play":
            if pause_btn.collidepoint(p): go_to_pause()
        elif state=="paused":
            if pygame.Rect(65,360,350,72).collidepoint(p):
                state="play"; music_resume(); play_sound("button")
            elif pygame.Rect(65,455,350,68).collidepoint(p): start_game()
            elif pygame.Rect(65,545,350,62).collidepoint(p):
                state="menu"; music_pause(); play_sound("button")
        elif state=="over":
            if pygame.Rect(65,455,350,72).collidepoint(p): start_game()
            elif pygame.Rect(65,550,350,62).collidepoint(p):
                state="menu"; music_pause(); play_sound("button")

    active=set()
    for p in touches.values():
        if left_btn.collidepoint(p): active.add("left")
        if right_btn.collidepoint(p): active.add("right")
        if up_btn.collidepoint(p): active.add("up")
        if down_btn.collidepoint(p): active.add("down")

    k=pygame.key.get_pressed()
    left=k[pygame.K_LEFT] or k[pygame.K_a] or "left" in active
    right=k[pygame.K_RIGHT] or k[pygame.K_d] or "right" in active
    up=k[pygame.K_UP] or k[pygame.K_w] or "up" in active
    down=k[pygame.K_DOWN] or k[pygame.K_s] or "down" in active

    if state=="menu":
        screen.fill((28,112,184))
        pygame.draw.circle(screen,(255,220,85),(390,100),43)
        pygame.draw.ellipse(screen,(75,185,80),(-80,500,650,450))
        pygame.draw.ellipse(screen,(45,150,65),(-100,620,700,350))
        txt("CAR RUSH",BIG,WHITE,W//2,205)
        txt("ENDLESS RACING",FONT,YELLOW,W//2,260)
        car(W//2,365,player_color,1.25,True)
        panel((48,420,384,46),(16,55,100))
        txt("BEST SCORE  "+str(high_score),FONT,YELLOW,W//2,443)
        button("PLAY",(65,490,350,76),GREEN)
        txt("DODGE TRAFFIC  •  COLLECT COINS",SMALL,WHITE,W//2,615)
        txt("The road never ends. How far can you go?",SMALL,WHITE,W//2,650)
        txt("Touch arrows to steer and move",SMALL,WHITE,W//2,682)

    elif state=="play":
        music_play()
        game["elapsed"]+=dt
        speed=min(560,300+game["elapsed"]*3.2)
        game["offset"]=(game["offset"]+speed*dt)%115
        road(game["offset"])
        if left: game["px"]-=285*dt
        if right: game["px"]+=285*dt
        if up: game["py"]-=180*dt
        if down: game["py"]+=180*dt
        game["px"]=max(88,min(392,game["px"]))
        game["py"]=max(220,min(635,game["py"]))

        game["spawn"]+=dt
        spawn_interval=max(.42,1.05-game["elapsed"]*.006)
        if game["spawn"]>spawn_interval:
            game["spawn"]=0
            game["traffic"].append([random.choice([115,240,365]),-65,
                random.choice([(35,130,245),(255,185,20),(30,32,40),(45,190,85)])])
        game["coin_spawn"]+=dt
        if game["coin_spawn"]>max(.62,1.05-game["elapsed"]*.002):
            game["coin_spawn"]=0
            game["coins"].append([random.choice([115,240,365]),-20])

        for c in game["traffic"][:]:
            c[1]+=(speed+game["score"]*.35)*dt
            car(c[0],c[1],c[2],.85)
            if abs(c[0]-game["px"])<40 and abs(c[1]-game["py"])<58:
                game["traffic"].remove(c)
                game["health"]-=1
                if game["health"]<=0:
                    finish_game()
                    state="over"
            elif c[1]>H+60:
                game["traffic"].remove(c)
                game["score"]+=1

        for c in game["coins"][:]:
            c[1]+=speed*dt
            coin(c[0],c[1])
            if abs(c[0]-game["px"])<32 and abs(c[1]-game["py"])<48:
                game["coins"].remove(c)
                game["coins_total"]+=1
                game["score"]+=5
                play_sound("coin")
            elif c[1]>H+25:
                game["coins"].remove(c)

        car(game["px"],game["py"],player_color,1,True)
        panel((8,8,360,88),(15,25,42))
        txt("SCORE  "+str(game["score"]),FONT,WHITE,105,35)
        txt("BEST  "+str(max(high_score,game["score"])),SMALL,YELLOW,95,72)
        txt("♥ "+str(game["health"]),FONT,(255,105,120),305,35)
        txt("COINS "+str(game["coins_total"]),SMALL,YELLOW,300,72)
        draw_controls()
        if game["score"]>high_score: save_best(game["score"])

    elif state=="paused":
        road(game["offset"])
        car(game["px"],game["py"],player_color,1,True)
        panel((35,245,410,390),(15,25,42))
        txt("PAUSED",BIG,WHITE,W//2,300)
        txt("SCORE  "+str(game["score"]),FONT,YELLOW,W//2,335)
        button("RESUME",(65,360,350,72),GREEN)
        button("RESTART",(65,455,350,68),BLUE)
        button("MAIN MENU",(65,545,350,62),(115,65,155))

    elif state=="over":
        screen.fill((24,45,78))
        txt("RUN OVER",BIG,(255,105,105),W//2,245)
        txt("SCORE  "+str(game["score"]),FONT,WHITE,W//2,320)
        txt("BEST  "+str(high_score),FONT,YELLOW,W//2,365)
        txt("COINS COLLECTED  "+str(game["coins_total"]),SMALL,WHITE,W//2,405)
        button("PLAY AGAIN",(65,455,350,72),GREEN)
        button("MAIN MENU",(65,550,350,62),BLUE)

    pygame.display.flip()

save_best(game["score"])
pygame.quit()
sys.exit()
