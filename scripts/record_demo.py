"""Record the three README videos (Network, Interview, Formulation Contrast) in browse/replay mode, as one
continuous take that is then cut at marked moments, so each video starts on exactly the frame the previous
one ends on. Patient: Emily (recorded interview + recorded Formulation Contrast round with Evelyn).

  patienttrace serve --port 7860 &                       # browse/replay mode: no GPU, no API key
  python scripts/record_demo.py http://localhost:7860 docs/media --ffmpeg /path/to/ffmpeg
  python scripts/record_demo.py - docs/media --ffmpeg /path/to/ffmpeg --encode-only     # re-encode the last capture

Captures full-resolution frames (Chrome screencast, 2880x1800) to OUTDIR/_take, then network/interview/contrast .mp4
(H.264, yuv420p, 2880x1800, 30 fps) and .gif previews (1280 px, 10 fps, 256-colour palette; trimmed to the middle part if
over 9.5 MB).
Light theme, 1440x900 viewport at deviceScaleFactor 2, a drawn cursor with a click ripple, smooth mouse moves.
Frames arrive as the page paints; the MP4s are a constant 30 fps."""
import base64, json, os, shutil, subprocess, sys, time
from playwright.sync_api import sync_playwright

args = [a for a in sys.argv[1:] if not a.startswith("--")]
URL, OUT = args[0].rstrip("/"), args[1]
FF = sys.argv[sys.argv.index("--ffmpeg") + 1] if "--ffmpeg" in sys.argv else shutil.which("ffmpeg")
TAKE = os.path.join(OUT, "_take"); os.makedirs(TAKE, exist_ok=True)
W, H = 1440, 900

# cursor dot + ripple on every click (Playwright recordings have no cursor); survives re-renders
CURSOR = """(() => { const add = () => { if (document.getElementById('rc-cur')) return;
  const st = document.createElement('style'); st.textContent = `
    #rc-cur{position:fixed;z-index:2147483647;width:16px;height:16px;margin:-8px 0 0 -8px;border-radius:50%;background:rgba(229,72,77,.85);
      border:2px solid #fff;box-shadow:0 1px 4px rgba(0,0,0,.35);pointer-events:none;left:-40px;top:-40px}
    .rc-rip{position:fixed;z-index:2147483646;width:14px;height:14px;margin:-7px 0 0 -7px;border-radius:50%;border:2px solid rgba(229,72,77,.9);
      pointer-events:none;animation:rcrip .55s ease-out forwards}
    @keyframes rcrip{to{transform:scale(3.6);opacity:0}}`; document.head.appendChild(st);
  const d = document.createElement('div'); d.id = 'rc-cur'; document.body.appendChild(d);
  addEventListener('mousemove', e => { d.style.left = e.clientX + 'px'; d.style.top = e.clientY + 'px'; }, true);
  addEventListener('mousedown', e => { const r = document.createElement('div'); r.className = 'rc-rip'; r.style.left = e.clientX + 'px'; r.style.top = e.clientY + 'px';
    document.body.appendChild(r); setTimeout(() => r.remove(), 700); }, true); };
  if (document.body) add(); else addEventListener('DOMContentLoaded', add); })();"""

def pause(pg, ms=1200): pg.wait_for_timeout(ms)
def move(pg, x, y, steps=25): pg.mouse.move(x, y, steps=steps); pg.wait_for_timeout(150)
def center(pg, sel):
    loc = pg.locator(sel).first; loc.scroll_into_view_if_needed(); b = loc.bounding_box()
    return b["x"] + b["width"] / 2, b["y"] + b["height"] / 2
def hover(pg, sel, ms=1200, edge=False):
    if edge:                                   # rest the cursor just left of the element, so it covers no text
        loc = pg.locator(sel).first; loc.scroll_into_view_if_needed(); b = loc.bounding_box(); move(pg, max(4, b["x"] - 14), b["y"] + min(18, b["height"] / 2))
    else:
        x, y = center(pg, sel); move(pg, x, y)
    pause(pg, ms)
def click(pg, sel, ms=1200):
    x, y = center(pg, sel); move(pg, x, y); pg.mouse.down(); pg.wait_for_timeout(60); pg.mouse.up(); pause(pg, ms)
def click_xy(pg, x, y, ms=1200, steps=6): move(pg, x, y, steps); pg.mouse.down(); pg.wait_for_timeout(60); pg.mouse.up(); pause(pg, ms)

FR = os.path.join(TAKE, "frames")
if "--encode-only" in sys.argv:                 # re-encode the frames captured by an earlier run
    _t = json.load(open(os.path.join(TAKE, "take.json"))); marks, frames = _t["marks"], _t["frames"]
else:
    marks = {}
    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={"width": W, "height": H}, device_scale_factor=2, color_scheme="light")
        ctx.add_init_script("try { localStorage.setItem('demoTheme', 'light'); } catch (e) {}")
        ctx.add_init_script(CURSOR)
        pg = ctx.new_page(); t0 = time.time(); mark = lambda k: marks.__setitem__(k, time.time())
        # capture: Chrome's screencast at full device resolution (2880x1800 JPEG q95), one frame per paint with its
        # timestamp (Playwright's own recorder downsizes to the viewport and compresses hard)
        FR = os.path.join(TAKE, "frames"); shutil.rmtree(FR, ignore_errors=True); os.makedirs(FR)
        frames = []; cdp = ctx.new_cdp_session(pg)
        def on_frame(ev):
            k = len(frames); open(os.path.join(FR, f"{k:06d}.jpg"), "wb").write(base64.b64decode(ev["data"]))
            frames.append(ev["metadata"].get("timestamp") or time.time())
            try: cdp.send("Page.screencastFrameAck", {"sessionId": ev["sessionId"]})
            except Exception: pass
        cdp.on("Page.screencastFrame", on_frame)
        cdp.send("Page.startScreencast", {"format": "jpeg", "quality": 95, "maxWidth": 2 * W, "maxHeight": 2 * H, "everyNthFrame": 1})
        last = [t0]
        def step(n): now = time.time(); print(f"  {now - t0:6.1f} s  (+{now - last[0]:4.1f})  {n}", flush=True); last[0] = now
        pg.goto(URL + "/"); pg.wait_for_selector(".choose-card"); pg.evaluate("document.documentElement.setAttribute('data-theme', 'light')")
        pg.add_style_tag(content="#iv-off, #fc-off { display: none !important; }")   # browse-mode "live is off" notes are not part of the story
        move(pg, W / 2, H / 2, 1); pause(pg, 1000)

        # ---------------- 1. Network ----------------
        mark("network_start"); pause(pg, 900)
        step("library")
        click(pg, ".choose-card[onclick*='goExisting']", 1200); pg.wait_for_selector(".pick-card")
        click(pg, "#filter-search", 300); pg.keyboard.type("Emily", delay=110); pause(pg, 800)
        hover(pg, ".pick-card:has-text('Emily')", 1700)
        click(pg, ".pick-card:has-text('Emily')", 800)
        click(pg, "#existing-generate", 400)
        pg.wait_for_selector("#graph-slot canvas", timeout=60000); pg.wait_for_function("App._ext.State.n3 && App._ext.State.n3.themeCount() > 0", timeout=60000)
        step("network shown")
        pause(pg, 1500)
        n3 = "App._ext.State.n3"
        nth = pg.evaluate(f"{n3}.themeCount()")
        order = pg.evaluate("""() => { const g = App._ext.State.graphs[App._ext.State.activeTab]; return g.groups.map((G, i) => [i, G.members.length]).sort((a, b) => b[1] - a[1]).map(x => x[0]); }""")
        for i in order[1:2] + order[:1]:                         # hover two themes so their tooltips show (biggest last)
            q = pg.evaluate(f"{n3}.screenPos('theme', {i})"); move(pg, q["x"], q["y"], 6); pause(pg, 1100)
        step("hovered themes")
        big = order[0]
        q = pg.evaluate(f"{n3}.screenPos('theme', {big})"); click_xy(pg, q["x"], q["y"], 2200)     # expand it in 3D
        mem = pg.evaluate(f"""() => {{ const g = App._ext.State.graphs[App._ext.State.activeTab]; return g.groups[{big}].members.map(k => (g.nodes.find(n => n.key === k || n.name === k) || {{name: k}}).name); }}""")
        step("theme expanded")
        node = mem[min(1, len(mem) - 1)]
        q = pg.evaluate(f"{n3}.screenPos('node', {json.dumps(node)})"); move(pg, q["x"], q["y"], 6); pause(pg, 900)
        click_xy(pg, q["x"], q["y"], 2400)                                                     # its details panel
        step("node panel")
        box = pg.locator("#graph-slot").bounding_box(); cx, cy = box["x"] + box["width"] * .28, box["y"] + box["height"] * .78
        move(pg, cx, cy, 6); pg.mouse.down(); pg.mouse.move(cx + 260, cy - 10, steps=9); pg.mouse.move(cx + 150, cy, steps=4); pg.mouse.up(); pause(pg, 1200)
        step("rotated")
        if pg.locator("#trace-select").count():
            x, y = center(pg, "#trace-select"); move(pg, x, y, 8); pause(pg, 600)
            opt = pg.evaluate("[...document.querySelectorAll('#trace-select option')].map(o => o.value).filter(Boolean)[0]")
            pg.select_option("#trace-select", opt); pause(pg, 3200)
        step("trace")
        b0 = pg.locator("#chat-btn").bounding_box(); move(pg, b0["x"] - 14, b0["y"] + b0["height"] / 2, 8); pause(pg, 1300)
        mark("network_end")

        # ---------------- 2. Interview ----------------
        mark("interview_start"); pause(pg, 600)
        click(pg, "#iv-rec-link", 500); pg.wait_for_selector("#screen-interview.active")
        pg.wait_for_function("document.querySelectorAll('#iv-log .iv-msg.p').length >= 3", timeout=90000); pause(pg, 2500)
        step("interview replayed")
        pg.evaluate("Interview.stopReplay()"); pause(pg, 800)
        P = pg.evaluate("Interview.state().turns.map((t, i) => t.who === 'p' ? i : -1).filter(i => i >= 0)")
        for i in (P[1], P[2]):
            sel = f'#iv-log [data-i="{i}"] .bubble'
            hover(pg, sel, 900); click(pg, sel, 600)
            hover(pg, "#iv-detail", 2600, edge=True)                          # the reply card: what she expresses / underneath / for the trainee
        step("reply cards")
        hover(pg, "#iv-contrast", 1600, edge=True)
        mark("interview_end")

        # ---------------- 3. Formulation Contrast ----------------
        mark("contrast_start"); pause(pg, 600)
        click(pg, "#iv-contrast", 600); pg.wait_for_selector(".pk-card", timeout=60000); pause(pg, 2300)
        cards = pg.locator(".pk-card")
        for k in range(min(2, cards.count())):
            c = f".pk-card:nth-child({k + 1})"
            if pg.locator(f"{c} .pk-qbtn").count(): click(pg, f"{c} .pk-qbtn", 1500)
        if pg.locator(".pk-card:has-text('Evelyn') .pk-why").count(): hover(pg, ".pk-card:has-text('Evelyn') .pk-why", 2000)
        step("picker")
        click(pg, ".pk-card:has-text('Evelyn') .pk-go", 600)          # a recorded pair opens its recording in browse mode
        pg.wait_for_selector("#screen-fc.active"); pause(pg, 1800)
        click(pg, "#fc-ctl button:has-text('Play')", 400)
        pg.wait_for_function("!FC.state().playing && FC.state().shown === FC.state().turns.length", timeout=90000); pause(pg, 1500)
        step("fc played")
        click(pg, "#fc-rows .fc-row.latest .fc-choice:has-text('Clearly different')", 1500)
        if pg.locator("#fc-rows .fc-row.latest .fc-readlink").count():
            click(pg, "#fc-rows .fc-row.latest .fc-readlink", 400); hover(pg, "#fc-rows .fc-row.latest .fc-reading", 2400, edge=True)
        click(pg, "#fc-ctl button:has-text('Finish and compare')", 400); pg.wait_for_selector("#fc-reveal:not(.hidden)", timeout=30000); pause(pg, 2500)
        if pg.locator("#fc-reveal .fc-learn").count():
            hover(pg, "#fc-reveal .fc-learn", 4600, edge=True)
        else:
            pause(pg, 3000)
        step("reveal")
        mark("contrast_end"); pause(pg, 500)
        try: cdp.send("Page.stopScreencast")
        except Exception: pass
        pg.wait_for_timeout(300); ctx.close(); b.close()
    json.dump({"marks": marks, "frames": frames}, open(os.path.join(TAKE, "take.json"), "w"))
    print(f"captured {len(frames)} frames over {frames[-1] - frames[0]:.0f} s", flush=True)

if not FF:
    sys.exit("no ffmpeg: pass --ffmpeg PATH to cut and encode")

def segment_list(a, z, path):
    """ffconcat list of the frames shown between a and z (epoch s), each held until the next one."""
    i0 = max([i for i, t in enumerate(frames) if t <= a] or [0])
    idx = [i0] + [i for i, t in enumerate(frames) if a < t < z]
    with open(path, "w") as f:
        f.write("ffconcat version 1.0\n")
        for j, i in enumerate(idx):
            t_next = frames[idx[j + 1]] if j + 1 < len(idx) else z
            f.write(f"file '{os.path.join(FR, f'{i:06d}.jpg')}'\nduration {max(0.001, t_next - max(frames[i], a)):.4f}\n")
        f.write(f"file '{os.path.join(FR, f'{idx[-1]:06d}.jpg')}'\n")       # concat demuxer: the last duration needs a following entry

def gif(src, dst, start, dur, width):
    vf = (f"fps=10,scale={width}:-1:flags=lanczos,split[s0][s1];[s0]palettegen=max_colors=256:stats_mode=full[p];"
          "[s1][p]paletteuse=dither=bayer:bayer_scale=5:diff_mode=rectangle")
    subprocess.run([FF, "-y", "-loglevel", "error", "-ss", f"{start}", "-t", f"{dur}", "-i", src, "-vf", vf, dst], check=True)

for name in ("network", "interview", "contrast"):
    a, z = marks[name + "_start"], marks[name + "_end"]; d = z - a
    lst, mp4, g = os.path.join(TAKE, name + ".ffconcat"), os.path.join(OUT, name + ".mp4"), os.path.join(OUT, name + ".gif")
    segment_list(a, z, lst)
    for crf in (18, 20, 23):                                   # full 2x resolution; raise CRF only if over 10 MB
        subprocess.run([FF, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-vf", "fps=30,format=yuv420p",
                        "-c:v", "libx264", "-preset", "slow", "-crf", str(crf), "-tune", "animation", "-t", f"{d:.3f}", "-movflags", "+faststart", "-an", mp4], check=True)
        if os.path.getsize(mp4) < 10e6: break
    for start, dur, width in ((0, d, 1280), (max(0, d / 2 - 12), 24, 1280), (max(0, d / 2 - 9), 18, 1200)):
        gif(mp4, g, start, dur, width)                         # GIF preview <= 9.5 MB: full clip, else its middle part
        if os.path.getsize(g) <= 9.5e6: break
    print(f"{name}: {d:.1f} s  mp4 {os.path.getsize(mp4) / 1e6:.2f} MB (crf {crf})  gif {os.path.getsize(g) / 1e6:.2f} MB ({dur:.0f} s, {width} px)", flush=True)
