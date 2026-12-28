src=open('/tmp/dv.py').read()
src=src.replace("('jazz','ethiojazz','surf','gospel','rock','metal')","('soul','funk','rock','blues','gospel','country','metal','pop','punk','newwave','afrobeat','surf')").replace('wait_for_timeout(6500)','wait_for_timeout(4500)')
src=src.replace("return o})()","return Object.fromEntries(Object.entries(o).filter(([k])=>k.includes('snare')))})()")
import sys; exec(src)
