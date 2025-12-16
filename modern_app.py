import customtkinter as ctk
import tkinter
import json
import os
import sys
import threading
import time
import datetime
import pyotp
import multiprocessing 
import logging
import webview 
from playwright.sync_api import sync_playwright

# --- THEME CONFIGURATION ---
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("dark-blue")

COLORS = {
    "bg_main": "#101014",
    "bg_sidebar": "#16161a",
    "bg_card": "#1c1c21",
    "bg_popup": "#222229",
    "primary": "#2CC985", 
    "danger": "#FF4757", 
    "info": "#2E86DE",
    "warning": "#FFA502",
    "text_sub": "#bdc3c7"
}

DATA_FILE = "sites.json"

# =========================================
# HTML & CSS (Loader)
# =========================================
LOADER_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>The Scale of the Universe</title>
    <style>
        body { 
            margin: 0; overflow: hidden; background-color: #101014; 
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            -webkit-app-region: drag; user-select: none;
        }
        input, button, a, .no-drag { -webkit-app-region: no-drag !important; }
        canvas { display: block; position: absolute; top: 0; left: 0; z-index: 1; pointer-events: none;}
        #ui-layer { position: absolute; top: 0; left: 0; width: 100%; height: 100%; z-index: 10; pointer-events: none; }
        #ui-container {
            position: absolute; bottom: 50px; left: 50%; transform: translateX(-50%);
            width: 80%; max-width: 600px; text-align: center; color: white;
            background: rgba(0, 0, 0, 0.7); padding: 25px; border-radius: 15px;
            border: 1px solid rgba(255,255,255,0.15); backdrop-filter: blur(10px);
            pointer-events: auto; box-shadow: 0 10px 30px rgba(0,0,0,0.5); -webkit-app-region: no-drag; 
        }
        h1 { margin: 0; font-size: 28px; font-weight: 300; letter-spacing: 2px; text-transform: uppercase; }
        #scale-label { color: #4db8ff; font-weight: bold; font-size: 16px; margin-top: 5px; text-transform: uppercase; letter-spacing: 1px;}
        #info-text { font-size: 15px; color: #ccc; margin-top: 10px; height: 45px; line-height: 1.4;}
        #loading-indicator {
            position: absolute; top: 20px; right: 20px;
            color: #4db8ff; font-family: monospace; font-size: 14px;
            z-index: 20; pointer-events: none;
        }
        #enter-btn-container { margin-top: 20px; opacity: 1; position: relative; }
        .enter-btn {
            display: inline-block; text-decoration: none; color: rgba(255,255,255,0.5);
            border: 1px solid rgba(255,255,255,0.2); padding: 14px 40px; border-radius: 50px;
            font-weight: 600; background: rgba(0,0,0,0.3); text-transform: uppercase;
            letter-spacing: 2px; font-size: 13px; transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            cursor: not-allowed; min-width: 180px;
        }
        @keyframes pulse { 0% { opacity: 0.4; border-color: rgba(255,255,255,0.2); } 50% { opacity: 1; border-color: #4db8ff; } 100% { opacity: 0.4; border-color: rgba(255,255,255,0.2); } }
        .enter-btn.processing { animation: pulse 1.5s infinite; }
        .enter-btn.ready {
            color: #000; background: #2CC985; border-color: #2CC985;
            cursor: pointer; box-shadow: 0 0 20px rgba(44, 201, 133, 0.4);
            transform: scale(1.05); opacity: 1; animation: none;
        }
        .enter-btn.ready:hover { background: #25ef94; box-shadow: 0 0 30px rgba(44, 201, 133, 0.6); transform: scale(1.1); }
        #progress-container { width: 100%; height: 4px; background: rgba(255,255,255,0.1); margin-top: 15px; border-radius: 2px; overflow: hidden; }
        #progress-bar { width: 0%; height: 100%; background: #2CC985; transition: width 0.5s ease-out; box-shadow: 0 0 10px #2CC985; }
        .indeterminate { width: 30% !important; animation: slide 1.5s infinite linear; background: #4db8ff !important; box-shadow: 0 0 10px #4db8ff !important; }
        @keyframes slide { from { margin-left: -30%; } to { margin-left: 100%; } }
    </style>
</head>
<body>
    <div id="loading-indicator">SYSTEM STATUS: AUTHENTICATING...</div>
    <div id="ui-layer">
        <div id="ui-container">
            <h1 id="object-name">Proton</h1>
            <div id="scale-label">Scale: 10⁻¹⁵ meters</div>
            <div id="info-text">The building block of atomic nuclei.</div>
            <div id="enter-btn-container">
                <a id="action-btn" class="enter-btn processing no-drag">Logging In...</a>
                <div id="progress-container"><div id="progress-bar" class="indeterminate"></div></div>
            </div>
        </div>
    </div>
    <script type="importmap"> { "imports": { "three": "https://unpkg.com/three@0.160.0/build/three.module.js" } } </script>
    <script type="module">
        import * as THREE from 'three';
        window.setReadyState = function() {
            const btn = document.getElementById('action-btn');
            const indicator = document.getElementById('loading-indicator');
            const pBar = document.getElementById('progress-bar');
            indicator.innerText = "SYSTEM STATUS: READY"; indicator.style.color = "#2CC985";
            pBar.className = ""; pBar.style.width = "100%"; pBar.style.backgroundColor = "#2CC985"; pBar.style.boxShadow = "0 0 15px #2CC985";
            btn.className = "enter-btn ready no-drag"; btn.innerText = "LAUNCH SESSION";
            btn.onclick = function() { if(window.pywebview) { btn.innerText = "LAUNCHING..."; window.pywebview.api.trigger_launch(); } };
        };
        const scene = new THREE.Scene(); scene.fog = new THREE.FogExp2(0x101014, 0.02);
        const camera = new THREE.PerspectiveCamera(60, window.innerWidth / window.innerHeight, 0.01, 1000); camera.position.z = 5;
        const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
        renderer.setSize(window.innerWidth, window.innerHeight); renderer.setPixelRatio(window.devicePixelRatio); document.body.appendChild(renderer.domElement);
        scene.add(new THREE.AmbientLight(0x333333)); scene.add(new THREE.PointLight(0xffffff, 2, 50));
        function createTexture(type) {
            const canvas = document.createElement('canvas'); canvas.width = 512; canvas.height = 512; const ctx = canvas.getContext('2d');
            if(type==='particle'){ const grad=ctx.createRadialGradient(256,256,0,256,256,256); grad.addColorStop(0,'rgba(255,255,255,1)'); grad.addColorStop(1,'rgba(0,0,0,0)'); ctx.fillStyle=grad; ctx.fillRect(0,0,512,512); }
            else if (type==='sun') { ctx.fillStyle='#ffaa00'; ctx.fillRect(0,0,512,512); ctx.fillStyle='#ff4400'; for(let i=0;i<100;i++){ctx.beginPath();ctx.arc(Math.random()*512,Math.random()*512,Math.random()*30,0,Math.PI*2);ctx.fill();} }
            else if (type==='earth') { ctx.fillStyle='#001e4d'; ctx.fillRect(0,0,512,512); ctx.fillStyle='#2e8b57'; for(let i=0;i<50;i++){ctx.beginPath();ctx.arc(Math.random()*512,Math.random()*512,Math.random()*60,0,Math.PI*2);ctx.fill();} }
            else { ctx.fillStyle='white'; ctx.fillRect(0,0,512,512); const c=['red','blue','yellow','green','orange','white']; const w=512/6; c.forEach((k,i)=>{ctx.fillStyle=k; ctx.fillRect(i*w,0,w,512);}); }
            return new THREE.CanvasTexture(canvas);
        }
        const pTex = createTexture('particle'); const sTex = createTexture('sun'); const eTex = createTexture('earth'); const bTex = createTexture('ball');
        const stages = [
            { name:"Proton", scale:"10⁻¹⁵ m", info:"The subatomic foundation.", create:()=>{ const g=new THREE.Group(); const m=new THREE.Mesh(new THREE.SphereGeometry(1,32,32), new THREE.MeshBasicMaterial({color:0xff3333})); const s=new THREE.Sprite(new THREE.SpriteMaterial({map:pTex, color:0xffaaaa, blending:THREE.AdditiveBlending})); s.scale.set(4,4,4); g.add(m); g.add(s); return g; }, anim:(o,t)=>{o.rotation.y=t; o.children[1].material.opacity=0.5+Math.sin(t*5)*0.2;} },
            { name:"Atom", scale:"10⁻¹⁰ m", info:"Mostly empty space.", create:()=>{ const g=new THREE.Group(); g.add(new THREE.Mesh(new THREE.SphereGeometry(0.2), new THREE.MeshBasicMaterial({color:0xff0000}))); const s=new THREE.Mesh(new THREE.SphereGeometry(2,32,32), new THREE.MeshBasicMaterial({color:0x00aaff, transparent:true, opacity:0.1, wireframe:true})); g.add(s); const e=new THREE.Mesh(new THREE.SphereGeometry(0.08), new THREE.MeshBasicMaterial({color:0x00ffff})); e.userData={off:Math.random()}; g.add(e); return g; }, anim:(o,t)=>{o.children[2].position.set(Math.cos(t*3)*2, Math.sin(t*2), Math.sin(t*3)*2); o.rotation.z=t*0.2;} },
            { name:"DNA", scale:"10⁻⁸ m", info:"Blueprint of life.", create:()=>{ const g=new THREE.Group(); for(let i=-20;i<20;i++){ const y=i*0.2, t=i*0.5; const b1=new THREE.Mesh(new THREE.SphereGeometry(0.1), new THREE.MeshLambertMaterial({color:0x44ff44})); b1.position.set(Math.sin(t),y,Math.cos(t)); g.add(b1); const b2=new THREE.Mesh(new THREE.SphereGeometry(0.1), new THREE.MeshLambertMaterial({color:0x4444ff})); b2.position.set(-Math.sin(t),y,-Math.cos(t)); g.add(b2); } g.rotation.z=Math.PI/4; return g; }, anim:(o,t)=>{o.rotation.y=t*0.5;} },
            { name:"Beach Ball", scale:"0.5 m", info:"Human scale.", create:()=>{ const g=new THREE.Group(); g.add(new THREE.Mesh(new THREE.SphereGeometry(1.5,32,32), new THREE.MeshStandardMaterial({map:bTex, roughness:0.2}))); return g; }, anim:(o,t)=>{o.rotation.x=t; o.position.y=Math.sin(t)*0.2;} },
            { name:"Earth", scale:"10⁷ m", info:"Home.", create:()=>{ const g=new THREE.Group(); g.add(new THREE.Mesh(new THREE.SphereGeometry(2,64,64), new THREE.MeshStandardMaterial({map:eTex}))); g.add(new THREE.Mesh(new THREE.SphereGeometry(2.1,32,32), new THREE.MeshBasicMaterial({color:0x4488ff, transparent:true, opacity:0.1, side:THREE.BackSide}))); return g; }, anim:(o,t)=>{o.children[0].rotation.y=t*0.1;} },
            { name:"Sun", scale:"10⁹ m", info:"Our Star.", create:()=>{ const g=new THREE.Group(); g.add(new THREE.Mesh(new THREE.SphereGeometry(4,64,64), new THREE.MeshBasicMaterial({map:sTex}))); const s=new THREE.Sprite(new THREE.SpriteMaterial({map:pTex, color:0xffaa00, blending:THREE.AdditiveBlending})); s.scale.set(12,12,12); g.add(s); return g; }, anim:(o,t)=>{o.rotation.y=t*0.05;} },
            { name:"Solar System", scale:"10¹³ m", info:"Gravitational reach.", create:()=>{ const g=new THREE.Group(); g.add(new THREE.Mesh(new THREE.SphereGeometry(0.3), new THREE.MeshBasicMaterial({color:0xffff00}))); [1.5, 2.5, 3.5].forEach(r=>{ const c=new THREE.EllipseCurve(0,0,r,r,0,2*Math.PI); const pts=c.getPoints(50); const l=new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts), new THREE.LineBasicMaterial({color:0x555555})); l.rotation.x=Math.PI/2; g.add(l); const p=new THREE.Mesh(new THREE.SphereGeometry(0.1), new THREE.MeshBasicMaterial({color:0xaaaaaa})); p.userData={r:r, s:0.5/r, a:Math.random()*10}; g.add(p); }); return g; }, anim:(o,t)=>{o.children.forEach(c=>{if(c.userData.r){const a=c.userData.a+t*c.userData.s; c.position.set(Math.cos(a)*c.userData.r,0,Math.sin(a)*c.userData.r);}});} },
            { name:"Galaxy", scale:"10²¹ m", info:"Milky Way.", create:()=>{ const g=new THREE.Group(); const pos=[], col=[], c=new THREE.Color(); for(let i=0;i<2000;i++){ const r=i*0.005, ang=i*0.1, x=Math.cos(ang)*r*5+(Math.random()-0.5), z=Math.sin(ang)*r*5+(Math.random()-0.5); pos.push(x,(Math.random()-0.5)*0.5,z); c.setHSL(0.6,0.8,0.8); col.push(c.r,c.g,c.b); } const geo=new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(pos,3)); geo.setAttribute('color', new THREE.Float32BufferAttribute(col,3)); g.add(new THREE.Points(geo, new THREE.PointsMaterial({size:0.1, vertexColors:true, map:pTex, blending:THREE.AdditiveBlending, transparent:true}))); g.rotation.x=Math.PI/6; return g; }, anim:(o,t)=>{o.rotation.y=-t*0.1;} }
        ];
        const stageObjs = stages.map(s => { const o=s.create(); o.visible=false; scene.add(o); return o; });
        const starGeo=new THREE.BufferGeometry(), sp=[]; for(let i=0;i<1000;i++) sp.push((Math.random()-0.5)*200, (Math.random()-0.5)*200, (Math.random()-0.5)*200-50); starGeo.setAttribute('position', new THREE.Float32BufferAttribute(sp,3)); scene.add(new THREE.Points(starGeo, new THREE.PointsMaterial({color:0xffffff, size:0.5, transparent:true, opacity:0.5})));
        const els = { name:document.getElementById('object-name'), scale:document.getElementById('scale-label'), info:document.getElementById('info-text') };
        function animate(time) {
            requestAnimationFrame(animate); const t = time * 0.001; stageObjs.forEach((o,i) => { if(o.visible) stages[i].anim(o,t); });
            const speed = 0.0005; const total = stages.length; const rawVal = (time * speed) % total; const idx = Math.floor(rawVal); const progress = rawVal - idx;
            stageObjs.forEach((o,i) => { o.visible = false; if(i === idx) { o.visible = true; const s = 1 + (progress * 1.5); o.scale.set(s,s,s); setOp(o, 1 - Math.pow(progress, 3)); } else if(i === (idx + 1) % total) { o.visible = true; const s = 0.1 + (progress * 0.9); o.scale.set(s,s,s); setOp(o, Math.pow(progress, 2)); } });
            const textIdx = (progress > 0.5) ? (idx + 1) % total : idx; const cur = stages[textIdx]; els.name.innerText = cur.name; els.scale.innerText = "Scale: " + cur.scale; els.info.innerText = cur.info;
            renderer.render(scene, camera);
        }
        function setOp(obj, op) { obj.traverse(c => { if(c.material) { if(Array.isArray(c.material)) c.material.forEach(m=>{m.transparent=true;m.opacity=op;}); else {c.material.transparent=true;c.material.opacity=op;} } }); }
        window.addEventListener('resize', () => { camera.aspect=window.innerWidth/window.innerHeight; camera.updateProjectionMatrix(); renderer.setSize(window.innerWidth, window.innerHeight); });
        animate(0);
    </script>
</body>
</html>
"""

# =========================================
# PROCESS FOR LOADER
# =========================================

class LoaderApi:
    def __init__(self, out_queue):
        self.out_queue = out_queue
        self.window = None

    def trigger_launch(self):
        self.out_queue.put("LAUNCH_CLICKED")

def run_loader_process(in_queue, out_queue):
    sys.stderr = open(os.devnull, 'w')
    api = LoaderApi(out_queue)
    window = webview.create_window("Loading", html=LOADER_HTML, fullscreen=True, frameless=True, on_top=True, background_color=COLORS["bg_main"], js_api=api)
    api.window = window
    def check_queue():
        while True:
            if not in_queue.empty():
                cmd = in_queue.get()
                if cmd == "STOP": window.destroy(); break
                elif cmd == "READY": 
                    try: window.evaluate_js("setReadyState()")
                    except: pass
            time.sleep(0.1)
    webview.start(check_queue)

# =========================================
# HELPER: AUTO-DETECT SELECTORS
# =========================================
def detect_selectors(url):
    """
    Launches a headless browser to find login fields on the given URL.
    Returns a dict with detected selectors or None if failed.
    """
    detected = {"sel_user": "", "sel_pass": "", "sel_btn": "", "sel_otp": ""}
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            try:
                page.goto(url, timeout=15000)
            except:
                browser.close()
                return detected

            # heuristic: Username
            # Common IDs and names
            for s in ["input[name='email']", "input[name='username']", "input[id='email']", "input[id='username']", "input[type='email']", "input[type='text']"]:
                if page.locator(s).first.is_visible():
                    detected["sel_user"] = s
                    break
            
            # heuristic: Password
            if page.locator("input[type='password']").first.is_visible():
                detected["sel_pass"] = "input[type='password']"

            # heuristic: Submit Button
            for s in ["button[type='submit']", "input[type='submit']", "button:has-text('Log In')", "button:has-text('Sign In')"]:
                if page.locator(s).first.is_visible():
                    detected["sel_btn"] = s
                    break
            
            browser.close()
    except Exception as e:
        print(f"Detection failed: {e}")
    
    return detected

# =========================================
# MAIN APPLICATION
# =========================================
class PopupBase(ctk.CTkToplevel):
    def __init__(self, parent, title, width, height):
        super().__init__(parent)
        self.title(title)
        self.geometry(f"{width}x{height}")
        self.configure(fg_color=COLORS["bg_popup"])
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()
        self.center_window(parent, width, height)

    def center_window(self, parent, w, h):
        self.update_idletasks()
        x = parent.winfo_x() + (parent.winfo_width() // 2) - (w // 2)
        y = parent.winfo_y() + (parent.winfo_height() // 2) - (h // 2)
        self.geometry(f"+{x}+{y}")

class ThemeInputDialog(PopupBase):
    def __init__(self, parent, title="Input", prompt="Enter value:"):
        super().__init__(parent, title, 380, 200)
        self.value = None
        self.label = ctk.CTkLabel(self, text=prompt, font=ctk.CTkFont(size=15, weight="bold"))
        self.label.pack(pady=(20, 10), padx=20, anchor="w")
        self.entry = ctk.CTkEntry(self, height=40, border_width=1, corner_radius=8,
                                  fg_color=COLORS["bg_card"], border_color="#444444", text_color="white")
        self.entry.pack(pady=5, padx=20, fill="x")
        self.entry.focus_set()
        self.entry.bind("<Return>", self.on_confirm)
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(pady=20, padx=20, fill="x", side="bottom")
        self.cancel_btn = ctk.CTkButton(btn_frame, text="Cancel", command=self.destroy,
                                        fg_color=COLORS["danger"], hover_color="#d63031", width=100)
        self.cancel_btn.pack(side="right", padx=(10, 0))
        self.ok_btn = ctk.CTkButton(btn_frame, text="OK", command=self.on_confirm,
                                    fg_color=COLORS["primary"], hover_color="#20bf7e", text_color="black", width=100)
        self.ok_btn.pack(side="right")

    def on_confirm(self, event=None):
        self.value = self.entry.get()
        self.destroy()
        
    def get_input(self):
        self.wait_window()
        return self.value

class ThemeMessageDialog(PopupBase):
    def __init__(self, parent, title, message, type="info"):
        super().__init__(parent, title, 400, 180)
        icons = {"info": ("ℹ️", COLORS["info"]), "warning": ("⚠️", COLORS["warning"]), "error": ("❌", COLORS["danger"])}
        icon_text, icon_color = icons.get(type, icons["info"])
        content_frame = ctk.CTkFrame(self, fg_color="transparent")
        content_frame.pack(pady=(25, 20), padx=20, fill="x")
        icon_lbl = ctk.CTkLabel(content_frame, text=icon_text, text_color=icon_color, font=ctk.CTkFont(size=36))
        icon_lbl.pack(side="left", padx=(0, 15))
        msg_lbl = ctk.CTkLabel(content_frame, text=message, anchor="w", justify="left",
                               font=ctk.CTkFont(size=14), wraplength=300)
        msg_lbl.pack(side="left", fill="x")
        btn_color = icon_color if type != "warning" else COLORS["primary"]
        text_col = "white" if type != "warning" else "black"
        ok_btn = ctk.CTkButton(self, text="OK", command=self.destroy, width=100,
                               fg_color=btn_color, text_color=text_col, font=ctk.CTkFont(weight="bold"))
        ok_btn.pack(side="bottom", pady=20)
    
    def show(self):
        self.wait_window()

class ModernAutoLogin(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("AutoLogin Manager")
        self.geometry("1100x750")
        self.configure(fg_color=COLORS["bg_main"])
        
        self.sites = self.load_data()
        self.scheduled_tasks = []
        self.current_site_name = None
        self.loader_process = None
        self.loader_in_queue = None
        self.loader_out_queue = None 

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.sidebar = ctk.CTkFrame(self, width=280, corner_radius=0, fg_color=COLORS["bg_sidebar"])
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_rowconfigure(3, weight=1)
        
        self.logo_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        self.logo_frame.grid(row=0, column=0, padx=20, pady=(30, 20), sticky="ew")
        ctk.CTkLabel(self.logo_frame, text="⚡ AutoLogin", font=ctk.CTkFont(size=22, weight="bold")).pack(anchor="w")

        self.add_btn = ctk.CTkButton(self.sidebar, text="+ New Website", command=self.add_new_site, 
                                     fg_color=COLORS["primary"], hover_color="#25A970", text_color="black",
                                     height=45, font=ctk.CTkFont(size=15, weight="bold"))
        self.add_btn.grid(row=1, column=0, padx=20, pady=10, sticky="ew")

        ctk.CTkLabel(self.sidebar, text="SAVED SITES", anchor="w", text_color=COLORS["text_sub"],
                     font=ctk.CTkFont(size=11, weight="bold")).grid(row=2, column=0, padx=25, pady=(20, 10), sticky="ew")

        self.site_scroll = ctk.CTkScrollableFrame(self.sidebar, fg_color="transparent")
        self.site_scroll.grid(row=3, column=0, sticky="nsew", padx=10, pady=0)
        
        self.delete_btn = ctk.CTkButton(self.sidebar, text="🗑 Delete Selected", command=self.delete_site, 
                                        fg_color=COLORS["danger"], hover_color="#FF6B81", height=40)
        self.delete_btn.grid(row=4, column=0, padx=20, pady=30, sticky="ew")

        self.main_frame = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.main_frame.grid(row=0, column=1, sticky="nsew", padx=40, pady=40)

        self.header_site_name = ctk.CTkLabel(self.main_frame, text="Select a site to edit", 
                                             font=ctk.CTkFont(size=24, weight="bold"), anchor="w")
        self.header_site_name.pack(fill="x", pady=(0, 20))

        self.form_container = ctk.CTkScrollableFrame(self.main_frame, fg_color="transparent")
        self.form_container.pack(fill="both", expand=True)
        self.entries = {}
        self.create_form_fields()

        self.action_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.action_frame.pack(fill="x", pady=20)

        self.save_btn = ctk.CTkButton(self.action_frame, text="💾 Save Changes", command=self.save_current_site,
                                      fg_color=COLORS["primary"], hover_color="#20bf7e", text_color="black", height=45)
        self.save_btn.pack(side="left", expand=True, fill="x", padx=(0, 10))

        self.launch_btn = ctk.CTkButton(self.action_frame, text="🚀 Quick Launch", command=self.quick_launch,
                                        fg_color=COLORS["info"], hover_color="#2275d8", height=45)
        self.launch_btn.pack(side="left", expand=True, fill="x", padx=10)

        self.sched_btn = ctk.CTkButton(self.action_frame, text="⏰ Schedule", command=self.schedule_dialog,
                                       fg_color=COLORS["warning"], hover_color="#e59607", text_color="black", height=45)
        self.sched_btn.pack(side="left", expand=True, fill="x", padx=(10, 0))

        self.stop_threads = False
        threading.Thread(target=self.scheduler_loop, daemon=True).start()
        self.refresh_sidebar()

    # --- LOADER MGMT ---
    def start_loading(self):
        if self.loader_process and self.loader_process.is_alive(): return
        self.loader_in_queue = multiprocessing.Queue()
        self.loader_out_queue = multiprocessing.Queue()
        self.loader_process = multiprocessing.Process(
            target=run_loader_process, 
            args=(self.loader_in_queue, self.loader_out_queue)
        )
        self.loader_process.start()

    def signal_ready(self):
        if self.loader_in_queue: self.loader_in_queue.put("READY")

    def stop_loading(self):
        if self.loader_in_queue: self.loader_in_queue.put("STOP")
        if self.loader_process:
            self.loader_process.join(timeout=2)
            if self.loader_process.is_alive(): 
                self.loader_process.terminate()

    # --- UI & DATA ---
    def create_form_fields(self):
        # MAIN FIELDS
        fields = [("Website Name", "name", "🌐"), ("Login URL", "url", "🔗"), ("Username", "username", "👤"), ("Password", "password", "🔒"), ("TOTP Secret", "totp", "🔑")]
        for l, k, i in fields: self.create_input_group(l, k, i)
        
        # HIDDEN SELECTORS (Advanced/Debug)
        self.advanced_frame = ctk.CTkFrame(self.form_container, fg_color="transparent")
        self.advanced_frame.pack(fill="x", pady=20)
        
        # Toggle Advanced
        self.adv_btn = ctk.CTkButton(self.advanced_frame, text="Show Advanced Selectors ▼", command=self.toggle_advanced,
                                     fg_color="transparent", border_width=1, border_color="#333", text_color="#888")
        self.adv_btn.pack(fill="x")
        
        self.selector_container = ctk.CTkFrame(self.advanced_frame, fg_color="transparent")
        # Hidden by default
        
        selectors = [("Username ID/CSS", "sel_user", "#"), ("Password ID/CSS", "sel_pass", "#"), ("Login Btn ID/CSS", "sel_btn", "🖱"), ("OTP Box ID/CSS", "sel_otp", "#")]
        for l, k, i in selectors: self.create_input_group(l, k, i, parent=self.selector_container, is_sel=True)

    def toggle_advanced(self):
        if self.selector_container.winfo_ismapped():
            self.selector_container.pack_forget()
            self.adv_btn.configure(text="Show Advanced Selectors ▼")
        else:
            self.selector_container.pack(fill="x", pady=10)
            self.adv_btn.configure(text="Hide Advanced Selectors ▲")

    def create_input_group(self, label, key, icon, parent=None, is_sel=False):
        p = parent if parent else self.form_container
        f = ctk.CTkFrame(p, fg_color="transparent")
        f.pack(fill="x", pady=5)
        ctk.CTkLabel(f, text=f"{icon} {label}", anchor="w", text_color=COLORS["info"] if is_sel else COLORS["text_sub"]).pack(fill="x")
        e = ctk.CTkEntry(f, height=35, border_width=1, fg_color=COLORS["bg_card"], border_color="#333333", show="*" if key in ["password", "totp"] else "")
        e.pack(fill="x")
        self.entries[key] = e

    def refresh_sidebar(self):
        for w in self.site_scroll.winfo_children(): w.destroy()
        for name in self.sites:
            bg = "#252529" if name == self.current_site_name else "transparent"
            fg = "white" if name == self.current_site_name else COLORS["text_sub"]
            btn = ctk.CTkButton(self.site_scroll, text=f"  🌐  {name}", anchor="w", fg_color=bg, hover_color="#252529", text_color=fg, height=35, command=lambda n=name: self.load_site_into_form(n))
            btn.pack(fill="x", pady=1)

    def load_site_into_form(self, name):
        self.current_site_name = name
        self.header_site_name.configure(text=f"Editing: {name}")
        self.refresh_sidebar()
        data = self.sites[name]
        self.entries['name'].delete(0, 'end'); self.entries['name'].insert(0, name)
        for k, e in self.entries.items():
            if k != 'name': e.delete(0, 'end'); e.insert(0, data.get(k, ""))

    def load_data(self): return json.load(open(DATA_FILE)) if os.path.exists(DATA_FILE) else {}
    def save_data(self): json.dump(self.sites, open(DATA_FILE, "w"), indent=4)

    def save_current_site(self):
        name = self.entries['name'].get()
        url = self.entries['url'].get()
        
        if not name or not url: 
            ThemeMessageDialog(self, "Error", "Name and URL are required.", "error").show()
            return

        # AUTO-DETECT SELECTORS IF MISSING
        if not self.entries['sel_user'].get() or not self.entries['sel_pass'].get():
            ThemeMessageDialog(self, "Auto-Detecting", "Detecting login fields... Please wait.", "info").show()
            detected = detect_selectors(url)
            for k, v in detected.items():
                if v and not self.entries[k].get(): # Only fill if empty
                    self.entries[k].delete(0, 'end')
                    self.entries[k].insert(0, v)
        
        # Save
        if self.current_site_name and name != self.current_site_name and self.current_site_name in self.sites: del self.sites[self.current_site_name]
        self.sites[name] = {k: self.entries[k].get() for k in self.entries if k != 'name'}
        self.current_site_name = name
        self.save_data()
        self.load_site_into_form(name)
        ThemeMessageDialog(self, "Saved", f"Settings for {name} saved!", "info").show()

    def add_new_site(self):
        dialog = ThemeInputDialog(self, title="New Website", prompt="Enter Website Name:")
        name = dialog.get_input()
        if name:
            self.sites[name] = {"url": "https://", "username": "", "password": "", "totp": "", "sel_user": "", "sel_pass": "", "sel_btn": "", "sel_otp": ""}
            self.save_data()
            self.load_site_into_form(name)

    def delete_site(self):
        if not self.current_site_name: return
        if tkinter.messagebox.askyesno("Delete", f"Delete {self.current_site_name}?"):
            del self.sites[self.current_site_name]
            self.current_site_name = None
            self.header_site_name.configure(text="Select a site")
            self.save_data()
            self.refresh_sidebar()

    def quick_launch(self):
        if not self.current_site_name:
            ThemeMessageDialog(self, "Warning", "Select a site first.", "warning").show()
            return
        data = self.sites.get(self.current_site_name)
        # We allow launch even if selectors are empty, but Playwright might fail.
        # The auto-detect happens on SAVE, so usually they are filled.
        threading.Thread(target=self.run_bot, args=(self.current_site_name,)).start()

    def get_otp(self, secret):
        try: return pyotp.TOTP(secret).now() if secret else None
        except: return None

    def schedule_dialog(self):
        if not self.current_site_name: return
        dialog = ThemeInputDialog(self, title="Schedule", prompt="Enter Time (HH:MM):")
        t = dialog.get_input()
        if t:
            try:
                datetime.datetime.strptime(t, '%H:%M')
                self.scheduled_tasks.append({"site": self.current_site_name, "time": t, "completed": False})
                ThemeMessageDialog(self, "Scheduled", f"Will launch {self.current_site_name} at {t}", "info").show()
            except ValueError:
                 ThemeMessageDialog(self, "Invalid Format", "Please use HH:MM format (e.g., 14:30)", "error").show()

    def scheduler_loop(self):
        while not self.stop_threads:
            now = datetime.datetime.now().strftime("%H:%M")
            for task in self.scheduled_tasks:
                if task["time"] == now and not task["completed"]:
                    task["completed"] = True
                    self.after(0, lambda n=task["site"]: threading.Thread(target=self.run_bot, args=(n,)).start())
            time.sleep(10)

    # --- BOT LOGIC ---
    def run_bot(self, site_name):
        self.after(0, self.start_loading)
        time.sleep(2.0) 
        
        data = self.sites.get(site_name)
        final_url = ""

        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True, args=["--incognito"])
                page = browser.new_page()
                page.goto(data['url'])
                
                # Check for selectors
                if data['sel_user']: page.fill(data['sel_user'], data['username'])
                if data['sel_pass']: page.fill(data['sel_pass'], data['password'])
                
                if data['sel_btn']:
                    try: page.click(data['sel_btn'], timeout=2000)
                    except: page.keyboard.press("Enter")
                else: page.keyboard.press("Enter")
                
                if data['totp'] and data['sel_otp']:
                    try:
                        page.wait_for_selector(data['sel_otp'], timeout=5000)
                        otp = self.get_otp(data['totp'])
                        if otp: page.fill(data['sel_otp'], otp); page.keyboard.press("Enter")
                    except: pass 
                
                page.wait_for_timeout(5000) 
                final_url = page.url 
                browser.contexts[0].storage_state(path="temp.json")
                browser.close()
                
        except Exception as e:
            self.stop_loading()
            self.after(0, lambda: ThemeMessageDialog(self, "Login Error", str(e), "error").show())
            return

        self.signal_ready() 

        launch_confirmed = False
        if self.loader_process:
            while self.loader_process.is_alive():
                if not self.loader_out_queue.empty():
                    msg = self.loader_out_queue.get()
                    if msg == "LAUNCH_CLICKED":
                        launch_confirmed = True
                        break
                time.sleep(0.1)

        self.stop_loading()

        if not launch_confirmed: return 

        try:
            with sync_playwright() as p:
                bv = p.chromium.launch(headless=False, args=["--incognito"])
                if os.path.exists("temp.json"): cv = bv.new_context(storage_state="temp.json")
                else: cv = bv.new_context()
                pv = cv.new_page()
                target_url = final_url if ("login" not in final_url and "signin" not in final_url) else data['url']
                pv.goto(target_url)
                while bv.contexts: time.sleep(1)
        except Exception as e:
            self.after(0, lambda: ThemeMessageDialog(self, "Launch Error", str(e), "error").show())
        finally:
            if os.path.exists("temp.json"): os.remove("temp.json")

if __name__ == "__main__":
    multiprocessing.freeze_support()
    app = ModernAutoLogin()
    app.mainloop()