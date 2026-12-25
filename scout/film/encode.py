from pathlib import Path
import subprocess,sys,time,os
name='Flight-OneTake'
src=Path('frames')
grade="""scale=in_range=full:out_range=full:in_color_matrix=bt601,format=gbrp,curves=r='0/0.012 0.11/0.079 0.31/0.291 0.63/0.636 1/1':g='0/0.016 0.11/0.092 0.31/0.309 0.63/0.648 1/0.998':b='0/0.021 0.11/0.096 0.31/0.308 0.63/0.614 1/0.951'"""
prefix=['ffmpeg','-hide_banner','-y','-loglevel','error','-stats','-threads','2','-f','image2pipe','-vcodec','mjpeg','-framerate','60','-i','pipe:0']
filt=f"""[0:v]{grade},scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd,format=yuv420p[picture]"""
prefix+=['-i','mix.wav']
cmd=prefix+['-filter_complex_threads','3','-filter_complex',filt,'-map','[picture]','-map','1:a','-t','120','-c:v','h264_videotoolbox','-profile:v','high','-level:v','5.2','-g','90','-b:v','96M','-maxrate','132M','-bufsize','156M','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','288k','-ar','48000','-movflags','+faststart','-metadata','title=霍格沃茨 · '+'穿过钟楼 · 一镜到底'+' | 4K UHD','-metadata','comment=Hogwarts | An architectural study. Original instrumental score and sound effects generated with Sound.',name+'.mp4']
proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
try:
 for i in range(7200):
  p=src/f'{i:05d}.jpg'
  t=time.monotonic()
  while not p.exists():
   if proc.poll() is not None:raise RuntimeError('Encoder stopped')
   if time.monotonic()-t>1600:raise RuntimeError('Waiting on '+str(p))
   time.sleep(.15)
  proc.stdin.write(p.read_bytes())
  if i%96==0:Path(name+'.progress').write_text(f'{i}/7200')
finally:
 proc.stdin.close()
 x=proc.wait()
 if x:raise RuntimeError('Encode status '+str(x))
Path(name+'.progress').write_text('7200/7200 DONE')
