import os,sys,time
import studio as s, chasing, hardware, dial, cabinet
from pathlib import Path
from mathutils import Vector
import bpy
args=sys.argv[1:]
def run(name,width,quality):
    finish=name if name in ('new','oxblood','blend','grown','burl','joiner','maple','rub','bare','touch','stored') else 'used'
    coupon=name.startswith('coupon-')
    if coupon:finish=name.split('-')[1]
    mode='day' if name in ['new','lift','pull','study','moth','rim','drawer','skim'] else name
    m=s.start(finish)
    t=time.time()
    cabinet.cabinet(m,'blend' if finish in ('rub','touch','bare','stored') else finish)
    print('Joinery ready',time.time()-t)
    hardware.build(m,52 if name=='pull' else 34 if name=='lift' else 0)
    chasing.build(m)
    if name in ('stamp','press'):chasing.flatten()
    dial.build(m)
    print('Metal ready',time.time()-t)
    views={
      'moth':((226,423,13),(390,435),(-.54,-.27)),
      'press':((226,423,13),(390,435),(-.54,-.27)),
      'rim':((459,534,25),(405,305),(.37,.45)),
      'drawer':((270,113,15),(420,183),(-.76,.13)),
      'pull':((270,113,15),(420,183),(-.76,.13)),
      'skim':((602,358,16),(1300,752),(-.46,.38))
    }
    cen,size,slope=views.get(name,((600,360,0),(1200,720),(0,0)))
    if coupon:cen,size,slope=(431,102,17),(738,177),(-.24,.15)
    if name.startswith('yaw'):
        from math import radians,tan
        slope=(tan(radians(int(name[3:]))),0.)
    s.render('.work/'+name+'.png',center=cen,size=size,width=width,samples=quality,threads=9,mode=mode,slope=slope)
    print('Total',time.time()-t)
for name in args[0].split(','):run(name,int(args[1]),int(args[2]))


