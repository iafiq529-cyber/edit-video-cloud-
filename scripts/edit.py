import subprocess, sys
src, out_dir = sys.argv[1], sys.argv[2]
# (source start sec, duration sec, zoom) -- every cut lands on a 0.5s grid (120 BPM)
segs = [
 (0.00,1.0,1.00),(7.25,1.0,1.12),(2.75,1.0,1.00),(12.00,0.5,1.15),
 (1.25,0.5,1.00),(4.50,1.0,1.10),(8.50,1.0,1.00),(10.25,0.5,1.15),
 (3.75,0.5,1.00),(5.75,1.0,1.10),(1.75,1.0,1.00),(9.50,0.5,1.12),
 (11.00,1.0,1.00),(13.00,1.0,1.08),
]
FPS=24
parts=[]; labels=[]
for i,(s,d,z) in enumerate(segs):
    sf=round(s*FPS); nf=round(d*FPS)
    f=f"[0:v]trim=start_frame={sf}:end_frame={sf+nf},setpts=PTS-STARTPTS"
    if z!=1.0:
        f+=f",crop=iw/{z}:ih/{z}:(iw-iw/{z})/2:(ih-ih/{z})/2,scale=1080:1920:flags=lanczos"
    f+=f",setsar=1[v{i}]"
    parts.append(f); labels.append(f"[v{i}]")
total=sum(d for _,d,_ in segs)
vf=";".join(parts)+";"+"".join(labels)+f"concat=n={len(segs)}:v=1:a=0[v]"
enc=["-c:v","libx264","-preset","slow","-crf","17","-pix_fmt","yuv420p","-r",str(FPS),"-movflags","+faststart"]
# 1) silent track (add TikTok/CapCut sound later)
subprocess.run(["ffmpeg","-y","-v","error","-i",src,"-f","lavfi","-t",str(total),"-i","anullsrc=r=44100:cl=stereo",
  "-filter_complex",vf,"-map","[v]","-map","1:a",*enc,"-c:a","aac","-b:a","128k","-shortest",f"{out_dir}/keelat_jumpcut_tanpa_lagu.mp4"],check=True)
# 2) same cut with a simple generated 120 BPM beat so you can feel the sync
p="mod(t,0.5)"; q="mod(t+0.25,0.5)"; b="mod(t+0.5,1)"
kick=f"sin(2*PI*(45+160*exp(-{p}*35))*{p})*exp(-{p}*9)*0.9"
hat=f"(random(0)*2-1)*exp(-{q}*60)*0.18"
clap=f"(random(1)*2-1)*exp(-{b}*25)*0.35*lt({b},0.25)"
expr=f"({kick}+{hat}+{clap})*0.5"
subprocess.run(["ffmpeg","-y","-v","error","-i",f"{out_dir}/keelat_jumpcut_tanpa_lagu.mp4","-f","lavfi","-t",str(total),
  "-i",f"aevalsrc='{expr}|{expr}':s=44100","-map","0:v","-map","1:a","-c:v","copy","-c:a","aac","-b:a","192k","-shortest",
  f"{out_dir}/keelat_jumpcut_dengan_beat.mp4"],check=True)
print("total",total)
