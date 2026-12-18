# Tự động làm giàu thông tin khách hàng tiềm năng và đẩy vào CRM

> **Nhóm chuyên môn:** AI Agent, Tự động hóa & BI Dữ liệu | **Kho độc lập:** `vbc-official/aia-lead-enrichment-auto-crm` | **Giấy phép:** MIT

Xây dựng luồng tự động tiếp nhận Lead mới từ form/landing page, làm giàu thông tin doanh nghiệp (tra cứu MST công khai, website, ngành nghề, quy mô), chấm điểm Lead (Lead Scoring), chống trùng lặp và phân bổ tự động cho nhân viên Sales trên CRM.

---

## 1. Chức năng cốt lõi của Skill

Skill này giúp AI Agent và người dùng thực hiện trọn vẹn nghiệp vụ **Tự động làm giàu thông tin khách hàng tiềm năng và đẩy vào CRM** theo quy trình chuẩn hóa:
1. **Kiểm tra & thu thập đủ đầu vào bắt buộc:** Tự động rà soát 4 trường dữ liệu đầu vào trước khi xử lý.
2. **Thực thi theo quy trình 5 bước chuẩn:** Dẫn dắt từng bước từ phân tích điều kiện, áp dụng căn cứ pháp lý đến hoàn thiện hồ sơ/kết quả đầu ra.
3. **Kiểm soát rủi ro & nghiệm thu:** Áp dụng các quy tắc kiểm soát bắt buộc, cảnh báo lỗi thường gặp và xuất checklist nghiệm thu 4 điểm.

## 2. Khi nào kích hoạt & Câu lệnh gọi mẫu

- Nhân viên Sales nhận Lead từ form chỉ có tên, email và SĐT, phải mất 10-15 phút tự tìm kiếm xem công ty đó làm ngành gì, quy mô bao nhiêu trước khi gọi.
- Lead mới đổ về bị trùng với khách hàng đang chăm sóc trong CRM, gây ra tình trạng 2 nhân viên Sales cùng gọi làm phiền một khách.
- Cần phân loại nhanh Lead chất lượng cao (doanh nghiệp B2B đúng tệp) để ưu tiên gọi trong vòng 5 phút đầu tiên.

**Ví dụ câu lệnh gọi AI Agent (Prompt mẫu):**
- *"Áp dụng skill `aia-lead-enrichment-auto-crm` để thực hiện: Tự động làm giàu thông tin khách hàng tiềm năng và đẩy vào CRM."*
- *"Kiểm tra dữ liệu đầu vào và lập checklist nghiệm thu cho nghiệp vụ Tự động làm giàu thông tin khách hàng tiềm năng và đẩy vào CRM."*
- *"Hướng dẫn chi tiết từng bước và cảnh báo lỗi thường gặp khi làm Tự động làm giàu thông tin khách hàng tiềm năng và đẩy vào CRM."*

## 3. Căn cứ pháp lý & Chuẩn nghiệp vụ

- Nguyên tắc thu thập dữ liệu hợp pháp: chỉ làm giàu thông tin từ nguồn công khai hợp pháp (Cổng thông tin đăng ký doanh nghiệp/MST, website chính thức công ty) và dữ liệu nội bộ, không mua bán dữ liệu cá nhân trái phép.
- Quy tắc phân bổ công bằng và tốc độ phản hồi (Speed-to-Lead): Lead điểm cao phải được giao ngay cho Sales đang trực.
- Chống trùng lặp đa khóa (Multi-key Deduplication) theo SĐT chuẩn hóa, Email và Mã số thuế.

## 4. Dữ liệu đầu vào cần chuẩn bị

| Trường dữ liệu | Mô tả & Yêu cầu cụ thể |
| :--- | :--- |
| **Nguồn tiếp nhận Lead đầu vào** | Landing page, Facebook Lead Ads, Zalo Form hoặc Webhook từ website. |
| **Tiêu chí khách hàng lý tưởng (ICP)** | Ngành nghề mục tiêu, khu vực địa lý, quy mô nhân sự/vốn, chức danh người liên hệ. |
| **CRM đích & Quy tắc chia Lead** | HubSpot, Pipedrive, Zoho, Bitrix24 hoặc Lark/Sheets; cơ chế chia Round-robin hay theo khu vực/ngành. |
| **Nguồn tra cứu thông tin doanh nghiệp** | API tra cứu Mã số thuế công khai, tên miền email doanh nghiệp và website công ty. |

**Mẫu JSON đầu vào (`input.json`):**
```json
{
  "Nguồn tiếp nhận Lead đầu vào": "<Landing page, Facebook Lead Ads, Zalo Form hoặc >",
  "Tiêu chí khách hàng lý tưởng (ICP)": "<Ngành nghề mục tiêu, khu vực địa lý, quy mô nhân>",
  "CRM đích & Quy tắc chia Lead": "<HubSpot, Pipedrive, Zoho, Bitrix24 hoặc Lark/She>",
  "Nguồn tra cứu thông tin doanh nghiệp": "<API tra cứu Mã số thuế công khai, tên miền email>"
}
```

## 5. Quy trình thực hiện chi tiết từng bước

### Bước 1: Tiếp nhận, chuẩn hóa và kiểm tra trùng lặp trong CRM
  - Nhận webhook Lead mới, chuẩn hóa SĐT về dạng 0xxxxxxxxx, chuyển email về chữ thường và tách tên miền email (loại trừ gmail.com, yahoo.com).
  - Tìm kiếm trong CRM theo SĐT hoặc Email hoặc MST; nếu đã tồn tại thì cập nhật thêm ghi chú hoạt động mới cho Sales đang phụ trách thay vì tạo Lead mới.

### Bước 2: Làm giàu dữ liệu doanh nghiệp từ nguồn công khai
  - Nếu có MST hoặc tên công ty: tra cứu thông tin đăng ký doanh nghiệp công khai (Tên pháp nhân, Địa chỉ, Ngành nghề chính, Trạng thái hoạt động).
  - Nếu có website/tên miền doanh nghiệp: tóm tắt nhanh lĩnh vực hoạt động và sản phẩm dịch vụ từ trang chủ/giới thiệu bằng AI.

### Bước 3: Chấm điểm Lead (Lead Scoring) dựa trên Fit + Intent
  - Chấm điểm Fit theo mức độ khớp ICP (đúng ngành +30, có email công ty +15, đúng khu vực +15, quy mô phù hợp +20).
  - Chấm điểm Intent theo hành vi điền form (chọn gói doanh nghiệp +20, để lại ghi chú nhu cầu cụ thể +10) và phân hạng A/B/C.

### Bước 4: Đẩy vào CRM và phân bổ tự động (Lead Routing)
  - Tạo Deal/Lead trên CRM với đầy đủ thông tin đã làm giàu kèm tóm tắt 3 gạch đầu dòng giúp Sales nắm bối cảnh ngay.
  - Phân bổ cho Sales theo quy tắc (Hạng A giao ngay cho Senior Sales theo vòng tròn Round-robin; Hạng C đưa vào chuỗi Email nuôi dưỡng tự động).

### Bước 5: Thông báo tức thì và đo SLA tiếp nhận của Sales
  - Gửi tin nhắn Slack/Telegram/Zalo gắn thẻ Sales phụ trách kèm nút bấm mở thẳng hồ sơ CRM.
  - Theo dõi nếu sau 30 phút Lead hạng A chưa chuyển trạng thái 'Đã liên hệ' thì nhắc lại hoặc điều chuyển cho người khác.

## 6. Công thức, Định mức & Quy tắc kiểm soát

- Lead_Score = Fit_Score (0-70 điểm) + Intent_Score (0-30 điểm); Hạng A >= 75 điểm, Hạng B: 45-74 điểm, Hạng C < 45 điểm.
- Quy tắc chống trùng: Match(Normalized_Phone) OR Match(Lowercase_Email) -> Update Activity, DO NOT Create Duplicate.
- Bảo vệ nguồn dữ liệu: Không gọi scrape trái phép các mạng xã hội có điều khoản cấm thu thập tự động; ưu tiên tra cứu MST công khai và website doanh nghiệp.

## 7. Lỗi thường gặp & Checklist nghiệm thu

### Lỗi thực tế cần tránh
- [!] Không chuẩn hóa SĐT (+84 vs 0) trước khi tìm trùng khiến cùng một khách hàng tạo ra 2-3 hồ sơ khác nhau trên CRM.
- [!] Gửi Lead rác (spam, SĐT giả) thẳng vào nhóm Sales làm giảm uy tín hệ thống và khiến Sales bỏ qua cảnh báo.
- [!] Làm giàu thông tin quá chậm (> 5 phút) làm lỡ thời điểm vàng gọi lại khi khách hàng vừa điền form xong.

### Checklist đầu ra bắt buộc
- [ ] Luồng chuẩn hóa dữ liệu đầu vào và kiểm tra trùng đa khóa trên CRM.
- [ ] Module làm giàu thông tin doanh nghiệp từ MST công khai và website.
- [ ] Bảng công thức chấm điểm Lead Scoring (Fit + Intent) theo ICP công ty.
- [ ] Cơ chế phân bổ Lead tự động (Round-robin/Territory) kèm cảnh báo SLA phản hồi.

## 8. Hướng dẫn Cài đặt & Cấu trúc Kho

### Cài đặt trực tiếp vào dự án / công cụ AI
```bash
git clone https://github.com/vbc-official/aia-lead-enrichment-auto-crm.git
```

- **Antigravity Plugin:** chép thư mục này vào `%USERPROFILE%\.gemini\config\plugins\aia-lead-enrichment-auto-crm` (Windows) hoặc `~/.gemini/config/plugins/aia-lead-enrichment-auto-crm` (macOS/Linux).
- **Standalone Skill (Antigravity / Claude Code / Codex / Cursor / Gemini CLI):** chép `skills/aia-lead-enrichment-auto-crm/` vào `.agents/skills/aia-lead-enrichment-auto-crm` hoặc `.claude/skills/aia-lead-enrichment-auto-crm`.

### Cấu trúc tệp trong Repository
```text
aia-lead-enrichment-auto-crm/
├── SKILL.md                              # Hướng dẫn chuẩn cho AI Agent (YAML + 6 mục)
├── skills/aia-lead-enrichment-auto-crm/SKILL.md         # Bản tương thích Plugin/Agents
├── plugin.json                           # Metadata Antigravity Plugin
├── README.md                             # Tài liệu hướng dẫn đầy đủ
└── assets/icon.svg
```

## Giấy phép

MIT License - Copyright (c) 2026 Vietnam Enterprise Community Development Co., Ltd. (VBC).
