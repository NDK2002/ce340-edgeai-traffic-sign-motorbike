/** Run kiemTra() first to list the exact six planned moves. No deletion. */
const ROOT_ID = "1k-8P05v1hL_P8UKHAhiTPTjO7y77EDRU";
const PLAN = [
  {
    "file_id": "1nQQhg9VT0FNTeuPSH83b8atYwunDZSpA",
    "source_parent_id": "1WQGifF5AHKHzNTTPiLrHlmcyvpZEEf0f",
    "name": "ce340_espdet_pico_localizer_handoff.zip",
    "destination_folder": "_luu_tru",
    "new_name": "ce340_espdet_pico_localizer_handoff.zip"
  },
  {
    "file_id": "1dFx7KHAWZwwrj0TRMZE1dq_OlntVFem0",
    "source_parent_id": "1m2MIf68qhML-2GBz6iUKXTUAyH4mT8eh",
    "name": "ce340_dataset_v1.zip",
    "destination_folder": "_luu_tru",
    "new_name": "ce340_dataset_v1.zip"
  },
  {
    "file_id": "1tvR9xvK3dOS7icwuyvaq2ULUvb1j_WIz",
    "source_parent_id": "1m2MIf68qhML-2GBz6iUKXTUAyH4mT8eh",
    "name": "ce340_dataset_v2.zip",
    "destination_folder": "_luu_tru",
    "new_name": "ce340_dataset_v2.zip"
  },
  {
    "file_id": "1jHzJJb5h8MmgdAZwBCDISG0rSCVC5eZk",
    "source_parent_id": "1m2MIf68qhML-2GBz6iUKXTUAyH4mT8eh",
    "name": "ce340_roi_cls_v1.zip",
    "destination_folder": "_luu_tru",
    "new_name": "ce340_roi_cls_v1.zip"
  },
  {
    "file_id": "1pCSZIRnV4Xp6-yK2gTPuMdADO7zonU-p",
    "source_parent_id": "1k-8P05v1hL_P8UKHAhiTPTjO7y77EDRU",
    "name": "mock_outputs.zip",
    "destination_folder": "_luu_tru_tuan4_mock",
    "new_name": "TUAN4_CHI_KIEM_TRA_QUY_TRINH_mock_outputs.zip"
  },
  {
    "file_id": "15Q5YhzkGXLaepuouTi6HdJXjv-FugO35",
    "source_parent_id": "1k-8P05v1hL_P8UKHAhiTPTjO7y77EDRU",
    "name": "week7_roi_optimized_handoff.zip",
    "destination_folder": "_luu_tru",
    "new_name": "week7_roi_optimized_handoff.zip"
  }
];
const README = "# Chỉ mục bàn giao CE340 — Nhóm 007\n\nCập nhật 18/12/2026. Đây là file đã chuẩn bị để đặt ở thư mục gốc Drive. Tên/thư mục lưu trữ bên dưới là **phương án cần áp dụng**, chưa xác nhận đã di chuyển trên Drive.\n\n| Gói | Dùng cho phần nào | Trạng thái |\n|---|---|---|\n| `datasets/ce340_dataset_v3.zip` | Dataset hiện hành 3.275 ảnh, 4.177 bbox; phần dữ liệu và đánh giá YOLO v3 | Giữ ở dữ liệu hiện hành |\n| `datasets/ce340_roi_cls_v2.zip` | Crop cho ROI 11 lớp, 1.221 val / 602 test | Giữ ở dữ liệu hiện hành |\n| `AI_Models_Handoff/ROI_MobileNetV2_11classes_v2.zip` | FP32 ROI v2, batch 1, calibration 150 crop train; Bảng 4.1 và Slide 10 | Model huấn luyện tham chiếu |\n| `AI_Models_Handoff/ce340_week8_s8_roi11_int8_handoff_v2.zip` | INT8 S8 và FP32 TFLite do Sơn đóng gói; Slide 11, Bảng 4.4–4.5, phụ lục 17–18 | Gói TinyML hiện hành, không thay bằng bản v1 |\n| `AI_Models_Handoff/YOLOv8n_VRTSD_10classes_v3.zip` | Mốc đối chứng toàn ảnh: test mAP@0.5 73,69%, conf 0,531; Bảng 4.1/Slide 10 | Chưa kiểm chứng ESP32; chưa xác minh trùng nguồn pretrain |\n| `Week6_T5_T6/ce340_week6_real_handoff.zip` | Bảng Đợt 1: SSD/YOLO 160/YOLO 320 và số test/thời tiết cũ | Giữ để truy vết bảng lịch sử |\n| `Week6_T5_T6/ce340_week6_test_weather.zip` | Kịch bản thời tiết Tuần 6, không phải weather v3 | Giữ để truy vết |\n| `ce340_k5_3_demo_bench.zip` | Ảnh/video **đầu vào** bàn test 63 mẫu | Giữ; kết quả/log bo nằm trong repo, không nằm trong ZIP này |\n| `_luu_tru/week7_roi_optimized_handoff.zip` | ROI v1 13 đầu ra: val 85,30% / test 75,83% | Lịch sử, không phải ROI v2/S8 |\n| `_luu_tru/ce340_dataset_v1.zip`, `ce340_dataset_v2.zip`, `ce340_roi_cls_v1.zip` | Các phiên bản dữ liệu cũ | Lưu trữ; không dùng nhầm để chạy lại v3 |\n| `_luu_tru/ce340_espdet_pico_localizer_handoff.zip` | Detector một lớp thử nghiệm, test AP50 18,71% | Chưa dùng cho demo cuối |\n| `_luu_tru_tuan4_mock/TUAN4_CHI_KIEM_TRA_QUY_TRINH_mock_outputs.zip` | Chạy thử pipeline 5 ảnh, train=val=test | **Không phải benchmark thật**, không dùng cho kết luận độ chính xác |\n\nSố liệu chuẩn và lệnh mở lại: `03_models_benchmark/comparison/final_trung_review_20261218/README.md` trong repo. Metric classifier và detector khác nhau; số trên máy tính không phải FPS của ESP32. Kết quả playlist chọn lọc không thay cho toàn bộ bench.\n\nSố `86,75% / 80,00%` trong lịch sử là bản ghép nền `roi_classifier_context_balanced`, không phải gói `week7_roi_optimized_handoff.zip`. Nguồn checkpoint và SHA256 đã được lưu trong repo.\n\nThời tiết v3 được chạy lại sau gói bàn giao 09/12; xem `03_models_benchmark/comparison/issue25_clean_weather/` trong repo, không suy ra rằng ZIP YOLO cũ tự chứa toàn bộ báo cáo bổ sung.\n";

function kiemTra() {
  preflight().forEach(x => console.log(x.item.name + " -> " + x.item.destination_folder + "/" + x.item.new_name));
}

function preflight() {
  return PLAN.map(item => {
    const file = DriveApp.getFileById(item.file_id);
    if (![item.name, item.new_name].includes(file.getName())) throw new Error("Changed name: " + item.name);
    const parentIds = [];
    const parents = file.getParents();
    while (parents.hasNext()) parentIds.push(parents.next().getId());
    const root = DriveApp.getFolderById(ROOT_ID);
    const targets = root.getFoldersByName(item.destination_folder);
    const targetIds = [];
    while (targets.hasNext()) targetIds.push(targets.next().getId());
    if (targetIds.length > 1) throw new Error("Duplicate destination folders");
    if (!parentIds.includes(item.source_parent_id) && !targetIds.some(id => parentIds.includes(id))) {
      throw new Error("Unexpected parent; review before moving: " + item.name);
    }
    return {item, file};
  });
}

function sapXepVaTaoREADME() {
  const approved = preflight();
  const root = DriveApp.getFolderById(ROOT_ID);
  const folders = {};
  approved.forEach(({item, file}) => {
    if (!folders[item.destination_folder]) {
      const existing = root.getFoldersByName(item.destination_folder);
      folders[item.destination_folder] = existing.hasNext() ? existing.next() : root.createFolder(item.destination_folder);
    }
    file.moveTo(folders[item.destination_folder]);
    if (file.getName() !== item.new_name) file.setName(item.new_name);
    console.log("Moved " + item.name);
  });
  const content = README.replace("Tên/thư mục lưu trữ bên dưới là **phương án cần áp dụng**, chưa xác nhận đã di chuyển trên Drive.",
    "Đã áp dụng danh sách lưu trữ bằng script vào " + new Date().toISOString() + ".");
  const old = root.getFilesByName("README_DRIVE.md");
  if (old.hasNext()) old.next().setContent(content);
  else root.createFile("README_DRIVE.md", content, MimeType.PLAIN_TEXT);
  console.log("Done. Original file IDs/links preserved; nothing deleted.");
}
