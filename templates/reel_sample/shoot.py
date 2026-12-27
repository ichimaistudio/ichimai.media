"""見本ページの実演リールを撮る。
 python3 shoot.py <config.js> still <t,t,...> <出力フォルダ>
 python3 shoot.py <config.js> cover <cover.jpg>
 python3 shoot.py <config.js> video <out.mp4> [開始秒 終了秒]
長い動画は場面ごとに分けて同時に撮り、ffmpeg の concat（-c copy）でつなぐ。音は tools/music.py を volume=0.45 で足す。
時間は1コマずつ進める（ページの performance.now / Date.now / requestAnimationFrame を差し替え）。
"""
import sys,time,subprocess,threading,pathlib,http.server,functools,os
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[2]
CLOCK="""(()=>{if(window===top)return;let v=0,q=[],id=0;const b=Date.now();performance.now=()=>v;Date.now=()=>b+v;
window.requestAnimationFrame=f=>{q.push([++id,f]);return id};window.cancelAnimationFrame=i=>{q=q.filter(x=>x[0]!==i)};
const G=WebGL2RenderingContext.prototype,D=G.drawArraysInstanced;G.drawArraysInstanced=function(){if(!window.__skip)D.apply(this,arguments)};
window.__step=d=>{v+=d;const r=q;q=[];r.forEach(x=>x[1](v))}})()"""
cfgp,mode=sys.argv[1],sys.argv[2]
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
srv=http.server.ThreadingHTTPServer(("127.0.0.1",0),functools.partial(H,directory=str(ROOT)))
threading.Thread(target=srv.serve_forever,daemon=True).start()
base=f"http://127.0.0.1:{srv.server_port}"
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--font-render-hinting=none"])
    pg=b.new_page(viewport={"width":1080,"height":1920},device_scale_factor=1)
    pg.on("pageerror",lambda e:print("ERR",e))
    pg.add_init_script(CLOCK)
    def patch(route):   # 立体の画面を大きく描かせる（撮影のときだけ。元のページは変えない）
        r=route.fetch();t=r.text()
        t=t.replace("Math.min(window.devicePixelRatio||1,[2,1.4,1][tier])","(+new URLSearchParams(location.search).get('dpr')||2)")
        t=t.replace("SZ=1024","SZ=2048").replace("o=.9/1024.","o=1.3/2048.")
        route.fulfill(response=r,body=t)
    pg.route("**/sample/*/index.html*",patch)
    pg.goto(base+"/templates/reel_sample/stage.html");pg.wait_for_load_state("networkidle")
    pg.evaluate("(s)=>{init((0,eval)('('+s+')'))}",open(cfgp).read())
    txt=pg.evaluate("C.caps.map(c=>c.html).join('')+C.kick+(C.cover?C.cover.html:'')")
    pg.evaluate("(t)=>Promise.all(['800 76px \"Shippori Mincho\"','700 31px \"Zen Kaku Gothic New\"','500 38px Jost'].map(f=>document.fonts.load(f,t+'ICHIMAI.')))",txt)
    dur=pg.evaluate("C.dur");shot=lambda **k:pg.screenshot(type="jpeg",quality=k.pop("q",95),**k)
    if mode=="still":
        out=pathlib.Path(sys.argv[4]);out.mkdir(parents=True,exist_ok=True)
        for t in map(float,sys.argv[3].split(",")):
            pg.evaluate("t=>{cur=-1;return render(t,1)}",t);shot(path=str(out/f"s{t:05.2f}.jpg"))
    elif mode=="cover":
        pg.evaluate("""async()=>{const c=C.cover;document.body.classList.add('cover');C.scenes=[{t0:0,settle:1,fS:()=>c.S,fZ:()=>1}];C.full=Object.assign(C.full,c.full||{});C.caps=[{html:c.html,t0:0,t1:99}];C.logo=0;C.swipes=[];if(c.kick)C.kick=c.kick;C.dark=()=>c.dark||0;
          const S=C.scenes;init(Object.assign(C,{scenes:[]}));C.scenes=S;C.fY=()=>c.y;cur=-1;await render(0)}""")
        shot(path=sys.argv[3],q=93)
    else:
        a=float(sys.argv[4]) if len(sys.argv)>4 else 0;z=float(sys.argv[5]) if len(sys.argv)>5 else dur
        out=sys.argv[3];tmp=out[:-4]+".part.mp4"
        ff=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","image2pipe","-framerate","30","-c:v","mjpeg","-i","-","-vf","scale=in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-color_range","tv","-c:v","libx264","-preset","veryfast","-crf","18","-pix_fmt","yuv420p","-movflags","+faststart",tmp],stdin=subprocess.PIPE)
        T0=time.time()
        pg.evaluate("t=>render(t,1)",a) if a>0 and not pg.evaluate("a=>C.scenes.some(s=>Math.abs(s.t0-a)<1e-6)",a) else None  # 場面の途中から撮るとき
        for i in range(round(a*30),round(z*30)):
            pg.evaluate("t=>render(t)",i/30);ff.stdin.write(shot())
            if i%30==0:print(i,round(time.time()-T0),flush=True)
        ff.stdin.close();assert ff.wait()==0;os.replace(tmp,out)
    b.close()
