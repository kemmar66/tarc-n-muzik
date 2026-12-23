import os, http.server, socketserver, urllib.parse, subprocess, sys, imageio_ffmpeg

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
PORT = int(os.environ.get("PORT", 8765))

class MusicHandler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/":
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"Tarcin Bulut Muzik Sunucusu Aktif!")
            return
        if parsed.path != "/play":
            self.send_response(404); self.end_headers(); return
        qs = urllib.parse.parse_qs(parsed.query)
        q = qs.get("q", [""])[0].strip()
        if not q:
            self.send_response(400); self.end_headers(); return

        print(f"[TARCIN BULUT] Araniyor: {q}", flush=True)
        self.send_response(200)
        self.send_header("Content-Type", "audio/mpeg")
        self.end_headers()

        # Bulut IP'lerinde YouTube engeline karsi SoundCloud oncelikli, YouTube yedekli
        sources = [f"scsearch1:{q}", f"ytsearch1:{q}"]
        sent = 0
        for src in sources:
            yt_cmd = [
                sys.executable, "-m", "yt_dlp",
                "--no-playlist", "--quiet", "--no-warnings",
                "-f", "bestaudio/best",
                "-o", "-",
                src
            ]
            ff_cmd = [
                FFMPEG, "-loglevel", "error",
                "-i", "pipe:0",
                "-vn", "-ar", "44100", "-ac", "1", "-b:a", "128k",
                "-f", "mp3", "pipe:1"
            ]
            yt = subprocess.Popen(yt_cmd, stdout=subprocess.PIPE)
            ff = subprocess.Popen(ff_cmd, stdin=yt.stdout, stdout=subprocess.PIPE)
            yt.stdout.close()
            try:
                while True:
                    chunk = ff.stdout.read(4096)
                    if not chunk:
                        break
                    self.wfile.write(chunk)
                    sent += len(chunk)
            except Exception:
                sent = -1
                break
            finally:
                try: ff.kill()
                except Exception: pass
                try: yt.kill()
                except Exception: pass
            if sent > 16384:
                break

        print(f"[TARCIN BULUT] Tamamlandi ({max(sent,0) // 1024} KB): {q}", flush=True)

class ThreadedHTTPServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True

if __name__ == "__main__":
    print(f"Tarcin Bulut Muzik Sunucusu 0.0.0.0:{PORT} uzerinde hazir...", flush=True)
    ThreadedHTTPServer(("0.0.0.0", PORT), MusicHandler).serve_forever()