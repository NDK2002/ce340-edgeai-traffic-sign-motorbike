import csv, sys, numpy as np, cv2
sys.path.insert(0, "/Users/duyvu/Downloads/CE340.G12.LT.TTNT - Trí tuệ nhân tạo cho hệ thống nhúng/ce340-edgeai-traffic-sign-motorbike/05_firmware_esp32s3/traffic_sign_alert/tools")
from dumpin_compare import Int8Model, tflite_from_header, quantize, LABELS
from pathlib import Path
H=Path("/Users/duyvu/Downloads/CE340.G12.LT.TTNT - Trí tuệ nhân tạo cho hệ thống nhúng/ce340-edgeai-traffic-sign-motorbike/04_tinyml_optimization/traffic_sign_model_int8.h")
m=Int8Model(tflite_from_header(H))
cands={(r["src"], round(float(r["t_best"]),2)): r for r in csv.DictReader(open("candidates.csv"))}
segs=list(csv.DictReader(open("demo_right/timeline.csv")))
tiles=[]
for s in segs:
    cls=int(s["marks"].split(";")[0].split(":")[0])
    if cls<0: continue
    a=float(s["src_from_s"]); c=cands[(s["src"], round(a+6,2))]
    cap=cv2.VideoCapture(s["src"]); cap.set(cv2.CAP_PROP_POS_MSEC,(a+6)*1000); ok,f=cap.read()
    h,w=f.shape[:2]; cx,cy,sw=float(c["cx_frac"])*w,float(c["cy_frac"])*h,float(c["max_w_px"])
    res=[]
    for fill in (0.6,0.8):
        side=int(sw/fill); x0,y0=int(cx-side/2),int(cy-side/2)
        out=np.zeros((side,side,3),np.uint8)
        sx0,sy0,sx1,sy1=max(0,x0),max(0,y0),min(w,x0+side),min(h,y0+side)
        out[sy0-y0:sy1-y0, sx0-x0:sx1-x0]=f[sy0:sy1,sx0:sx1]
        rgb=cv2.cvtColor(cv2.resize(out,(128,128),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2RGB)
        p=m(quantize(rgb,0.0078431,-1)); i=int(np.argmax(p)); res.append(f"{LABELS[i]} {p[i]:.2f}")
        if fill==0.6: tiles.append(cv2.resize(cv2.cvtColor(rgb,cv2.COLOR_RGB2BGR),(160,160)))
    print(s["seg"], "gt", LABELS[cls], "| fill60:", res[0], "| fill80:", res[1], "| max_w", sw, "cy", c["cy_frac"])
cv2.imwrite("/tmp/clean_tiles.jpg", np.hstack(tiles))
