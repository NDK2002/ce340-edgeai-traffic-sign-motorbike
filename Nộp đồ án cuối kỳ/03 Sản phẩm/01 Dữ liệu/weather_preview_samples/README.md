# Ảnh minh họa 4 kịch bản thời tiết tổng hợp

Thư mục này chứa 20 ảnh minh họa (`sample_01..sample_05` × 4 kịch bản `rain`, `motion_blur`, `occlusion`, `night`) và lưới đối chiếu [`_grid_overview.jpg`](./_grid_overview.jpg), trích trực tiếp từ tập kiểm thử thật `ce340_week6_test_weather.zip` (seed 42) và gắn nhãn 10 lớp theo [`classes.yaml`](../classes.yaml) từ `ce340_dataset_v3.zip`.

Cả 5 ảnh gốc đều thuộc tập kiểm thử sạch (`audit/issue25/clean_test.csv`):

| Mẫu | Ảnh nguồn (`images/test/`) | Lớp trong ảnh (theo `classes.yaml`) |
| :--- | :--- | :--- |
| `sample_01` | `roboflow_vn__IMG_4166-MOV_out0092_png.rf.d809b0e7e5731c72c963896695097bf3.jpg` | `2: cam_re_phai`, `7: toc_do_50` |
| `sample_02` | `roboflow_vn__IMG_4194-MOV_out0034_png.rf.5ba08415a3cca766a6a24d30aab09dcb.jpg` | `3: cam_quay_dau` |
| `sample_03` | `roboflow_vn__IMG_4010-MOV_out0025_png.rf.a0590c7d848ef2c322f79bdb9e77a8f2.jpg` | `4: cam_xe_mo_to` (`P.104`) |
| `sample_04` | `roboflow_vn__IMG_4162-MOV_out0089_png.rf.c8efea2c147981b5217e089a0d1d47bf.jpg` | `8: toc_do_60` |
| `sample_05` | `vn_dashcam__3216.jpg` | `0: cam_di_nguoc_chieu` |
