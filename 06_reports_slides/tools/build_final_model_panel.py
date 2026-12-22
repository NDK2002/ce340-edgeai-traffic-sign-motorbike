"""Rebuild Slide 10 panel from frozen prediction summary; no training."""
from pathlib import Path
import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[2]
# Build an actual final-model figure from frozen CSV, not the old v2 detector plot.
summary=ROOT/'03_models_benchmark/comparison/issue25_clean_weather/summary.csv'
rows=list(csv.DictReader(summary.open(encoding='utf-8-sig')))
def metric(model,split,subset):
    found=[r for r in rows if r['model']==model and r['split']==split and r['subset']==subset]
    assert len(found)==1,(model,split,subset)
    return found[0]
def pct(v):return f'{float(v)*100:.2f}'.replace('.',',')+'%'
table=[]
for split,subset,label,scope in [('val','full','Val đầy đủ','1.221 / 11'),
                                ('test','full','Test đầy đủ','602 / 11'),
                                ('val','clean','Val sạch','332 / 9'),
                                ('test','clean','Test sạch','235 / 7')]:
    a=metric('roi_fp32',split,subset); b=metric('roi_int8',split,subset)
    table.append([label,scope,pct(a['value']),pct(a['macro_f1']),pct(b['value']),pct(b['macro_f1'])])
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':15})
fig=plt.figure(figsize=(14.6,6.3),facecolor='white')
ax=fig.add_axes([.01,.02,.98,.96]); ax.axis('off')
ax.text(.01,.95,'MODEL DEMO: MOBILENETV2 ROI · 128×128 · 10 BIỂN + NỀN',
        fontsize=20,weight='bold',color='#007f9c')
labels=['Tập đánh giá','Crop / lớp có mẫu','FP32 Top-1','FP32 Macro-F1','INT8 Top-1','INT8 Macro-F1']
t=ax.table(cellText=table,colLabels=labels,cellLoc='center',colWidths=[.17,.18,.16,.17,.16,.16],bbox=[.005,.46,.99,.43])
t.auto_set_font_size(False);t.set_fontsize(14)
for (row,col),cell in t.get_celld().items():
    cell.set_edgecolor('#cbd8de')
    cell.set_facecolor('#007f9c' if row==0 else '#eef5f7' if row%2 else 'white')
    if row==0:cell.get_text().set_color('white');cell.get_text().set_weight('bold')
ax.text(.01,.405,'Macro-P / Macro-R (đầy đủ 11 lớp): Val FP32 88,14% / 87,26% → INT8 85,37% / 83,74%  |  Test FP32 84,44% / 77,05% → INT8 81,56% / 72,47%.',
        fontsize=12.5,color='#1e232d')
ax.text(.01,.325,'ĐỐI CHỨNG TOÀN ẢNH: YOLOv8n VR-TSD · 640×640',fontsize=18,weight='bold',color='#007f9c')
ax.text(.01,.255,'Test 327 ảnh / 10 lớp: mAP@0.5 = 73,69% · mAP@0.5:0.95 = 52,03% (Val: 71,13% / 54,50%) · ngưỡng 0,531 chọn trên val.',fontsize=15.2)
ax.text(.01,.19,'Đánh giá trên máy tính; chưa đo tương thích, RAM hoặc FPS của YOLO trên ESP32-S3.',fontsize=14.5)
ax.text(.01,.11,'• ROI đo phân loại crop (argmax); chưa đo khả năng tự tìm biển toàn khung.',fontsize=13.5)
ax.text(.01,.058,'• Tập sạch thiếu lớp; chưa xác minh trùng nguồn tiền huấn luyện VR-TSD. Không coi là tập kiểm thử độc lập mới.',fontsize=13.5)
ax.text(.01,.005,'Nguồn: Kết quả dự đoán cố định trên tập val/test đầy đủ và tập sạch; Macro-F1/P/R tính trên các lớp có mẫu.',fontsize=11.5,color='#53636c')
figure=ROOT/'06_reports_slides/figures/fig_final_roi_yolo_comparison.png'
fig.savefig(figure,dpi=160,facecolor='white')
panel_pdf=figure.with_suffix('.pdf')
fig.savefig(panel_pdf,facecolor='white');plt.close(fig)
