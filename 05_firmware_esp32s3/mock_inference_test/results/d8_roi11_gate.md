# `[D8]-2` Chấm số đo `traffic_sign_int8` / `B_qvga_roi160`

Nguồn: `bench_roi11_soak30m.csv`

| Mục | Giá trị | Kết quả |
| :--- | :--- | :--- |
| Ảnh vào / kiểu | 128x128x3 INT8 | **ĐẠT** |
| Tensor Arena (KB) | 359.7 | **ĐẠT** |
| Invoke() arena psram (ms, TB/max) *(tham khảo)* | 284.21 / 284.22 | **KHÔNG ĐẠT** |
| Arena vừa SRAM trong (lúc benchmark) *(tham khảo)* | không - chỉ chạy được trên PSRAM | **CHƯA ĐO** |
| Arena của pipeline/soak nằm ở *(tham khảo)* | psram (396.6 KB, khối SRAM lớn nhất 216.0 KB) | **ĐẠT** |
| Độ trễ 1 khung B_qvga_roi160 (mục tiêu < 150 ms) | 302.18 ms (chụp 0.02 + cắt 3.96 + Invoke 298.20) | **KHÔNG ĐẠT** |
| FPS B_qvga_roi160 (mục tiêu >= 5) | 3.31 | **KHÔNG ĐẠT** |
| Soak: thời lượng / số mốc | 1800 s / 178 mốc (cần >= 1800 s, >= 180) | **KHÔNG ĐẠT** |
| Soak: lỗi chụp/suy luận | 0 | **ĐẠT** |
| Soak: FPS min - max *(tham khảo)* | 3.3 - 3.3 | **ĐẠT** |
| Soak: nhiệt độ chip (°C) *(tham khảo)* | 42.8 - 45.8 | **ĐẠT** |
| Soak: PSRAM trống đầu -> cuối (KB) | 7469 -> 7469 | **ĐẠT** |
| Số lần khởi động trong log *(tham khảo)* | 1 | **ĐẠT** |
| Dòng điện lúc chờ (mA, USB tester) | - | **CHƯA ĐO** |
| Dòng điện lúc chạy pipeline (mA) | - | **CHƯA ĐO** |

Kết luận: **chưa đạt** - Độ trễ 1 khung B_qvga_roi160 (mục tiêu < 150 ms): KHÔNG ĐẠT; FPS B_qvga_roi160 (mục tiêu >= 5): KHÔNG ĐẠT; Soak: thời lượng / số mốc: KHÔNG ĐẠT; Dòng điện lúc chờ (mA, USB tester): CHƯA ĐO; Dòng điện lúc chạy pipeline (mA): CHƯA ĐO.
