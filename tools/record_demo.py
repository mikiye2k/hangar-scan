"""Record the demo video: a scripted tour of the web app and the 3-D replay, with captions.

Needs the local site running (uvicorn app:app --port 7860) with two runs in runs_web/:
final_787_acc (the 787 at standard quality) and demo_collision (an object placed into
catwalk scanner N2). Writes docs/demo.mp4.

    pip install playwright imageio-ffmpeg && python -m playwright install chromium
    python tools/record_demo.py
"""
import shutil
import subprocess
import tempfile
from pathlib import Path

import imageio_ffmpeg
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
SITE = "http://localhost:7860"
OUT = ROOT / "docs" / "demo.mp4"
W, H = 1280, 720

CAPTION_JS = """(text) => {
  let el = document.getElementById('demo-caption');
  if (!el) {
    el = document.createElement('div'); el.id = 'demo-caption';
    el.style.cssText = 'position:fixed;left:50%;bottom:86px;transform:translateX(-50%);max-width:1150px;z-index:99;' +
      'background:rgba(10,12,16,.88);color:#fff;border:1px solid #f5b31a;border-radius:10px;padding:12px 20px;' +
      'font:600 19px/1.35 system-ui,Segoe UI,sans-serif;text-align:center;transition:opacity .3s';
    document.body.appendChild(el);
  }
  el.style.opacity = text ? 1 : 0; el.innerHTML = text || '';
}"""


def caption(page, text):
    page.evaluate(CAPTION_JS, text)


def seek(page, frac):
    page.evaluate("""(f) => { const s = document.getElementById('slider'); s.value = Math.round(f * 1000);
                     s.dispatchEvent(new Event('input')); }""", frac)


def pause(page):
    if "Pause" in page.inner_text("#play"):
        page.click("#play")


def viewer(page, run):
    page.goto(f"{SITE}/viewer/?run=/runs/{run}")
    page.wait_for_function("document.getElementById('total').textContent.includes('min')", timeout=60000)
    page.wait_for_timeout(2500)  # point clouds stream in


def end_card(page):
    page.set_content("""<body style="margin:0;background:#0f1216;color:#e6e9ee;font-family:system-ui,Segoe UI,sans-serif;
      display:grid;place-items:center;height:100vh"><div style="text-align:center;max-width:1000px">
      <div style="font-size:40px;font-weight:700;margin-bottom:10px">Hangar Scan Challenge</div>
      <div style="font-size:22px;color:#9aa4b2;margin-bottom:28px">13 fixed FARO Focus Premium scanners + a Clearpath Husky rover</div>
      <div style="font-size:24px;line-height:1.7">Boeing 787-10, standard quality:<br>
      <b style="color:#f5b31a">98.4%</b> of the surface within 10 mm &middot; <b style="color:#f5b31a">1.5 mm</b> RMS &middot;
      <b style="color:#f5b31a">24.4 min</b> &middot; <b style="color:#f5b31a">0</b> collisions</div>
      <div style="font-size:19px;color:#9aa4b2;margin-top:30px;line-height:1.7">github.com/mikiye2k/hangar-scan<br>
      mikiye2k--hangar-scan-web.us-east.modal.run</div></div></body>""")


def main():
    tmp = Path(tempfile.mkdtemp())
    with sync_playwright() as p:
        browser = p.chromium.launch(args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
        ctx = browser.new_context(viewport={"width": W, "height": H}, record_video_dir=str(tmp),
                                  record_video_size={"width": W, "height": H})
        page = ctx.new_page()

        # 1. the shareable link
        page.goto(SITE)
        page.wait_for_timeout(800)
        caption(page, "Upload any object STL. The system finds the object on its own, scans all of it<br>"
                      "and returns one stitched point cloud (PLY). Live mode shows the run in 3-D.")
        page.wait_for_timeout(5000)

        # 2. the 787 replay: locate, detect, fine scans
        viewer(page, "final_787_acc")
        page.select_option("#speed", "10")
        caption(page, "13 fixed FARO scanners on the roof and catwalks find the wall targets to locate themselves,<br>"
                      "then a quick dome scan detects the object")
        page.click("#play")
        page.wait_for_timeout(4500)
        caption(page, "Each scanner then scans only the window around the object (field of view in yellow)")
        page.wait_for_timeout(4000)

        # 3. the rover
        page.click("#camRover")
        page.select_option("#speed", "30")
        caption(page, "The Clearpath Husky (URDF model, turning wheels) scans the underside from 20 stations.<br>"
                      "Ouster lidar: position and path check (teal). SICK nanoScan3: stops for people.")
        page.wait_for_timeout(9000)
        page.select_option("#speed", "300")
        caption(page, "Planned path dashed, driven path red. The rover checks its battery before every station.")
        page.wait_for_timeout(5000)

        # 4. the result
        pause(page)
        seek(page, 1.0)
        page.click("#camOver")
        caption(page, "Result: 100 million points, 98.4% of the surface within 10 mm, 1.5 mm RMS error,<br>"
                      "24.4 min of simulated time, 0 collisions")
        page.wait_for_timeout(6000)

        # 5. collision detection
        viewer(page, "demo_collision")
        seek(page, 0.3)   # after the detection domes
        page.click("#camOver")
        caption(page, "Collision detection: here a test object is placed into catwalk scanner N2.<br>"
                      "The contact is caught and written to the run log with its time and the parts that touch.")
        page.wait_for_timeout(4500)
        page.click("#logrows .colrow")
        caption(page, "Clicking the collision flies the camera to it: the red COLLISION marker on scanner N2")
        page.wait_for_timeout(5500)

        # 6. end card
        caption(page, "")
        end_card(page)
        page.wait_for_timeout(5000)

        video = page.video.path()
        ctx.close()
        browser.close()
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    subprocess.run([ff, "-y", "-loglevel", "error", "-i", str(video), "-c:v", "libx264", "-pix_fmt", "yuv420p",
                    "-crf", "23", "-movflags", "+faststart", str(OUT)], check=True)
    shutil.rmtree(tmp, ignore_errors=True)
    print("wrote", OUT, f"{OUT.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
