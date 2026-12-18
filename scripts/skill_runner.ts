import fs from "node:fs";
import path from "node:path";

export interface SkillInputSpec {
  field: string;
  detail: string;
}

export interface WorkflowStepSpec {
  stepTitle: string;
  actions: string[];
}

export interface SkillSpecification {
  id: string;
  slug: string;
  title: string;
  description: string;
  category: string;
  language: string;
  inputsRequired: SkillInputSpec[];
  workflowSteps: WorkflowStepSpec[];
  rules: string[];
  pitfalls: string[];
  checklist: string[];
}

export interface ValidationSummary {
  slug: string;
  ready: boolean;
  readinessPercent: number;
  presentFields: string[];
  missingFields: string[];
}

export const SKILL_SPEC: SkillSpecification = {
  "id": "463",
  "slug": "aia-lead-enrichment-auto-crm",
  "title": "Tự động làm giàu thông tin khách hàng tiềm năng và đẩy vào CRM",
  "description": "Xây dựng luồng tự động tiếp nhận Lead mới từ form/landing page, làm giàu thông tin doanh nghiệp (tra cứu MST công khai, website, ngành nghề, quy mô), chấm điểm Lead (Lead Scoring), chống trùng lặp và phân bổ tự động cho nhân viên Sales trên CRM.",
  "category": "AI Agent, Tự động hóa & BI Dữ liệu",
  "language": "vi",
  "nd30Compliant": false,
  "inputsRequired": [
    {
      "field": "Nguồn tiếp nhận Lead đầu vào",
      "detail": "Landing page, Facebook Lead Ads, Zalo Form hoặc Webhook từ website."
    },
    {
      "field": "Tiêu chí khách hàng lý tưởng (ICP)",
      "detail": "Ngành nghề mục tiêu, khu vực địa lý, quy mô nhân sự/vốn, chức danh người liên hệ."
    },
    {
      "field": "CRM đích & Quy tắc chia Lead",
      "detail": "HubSpot, Pipedrive, Zoho, Bitrix24 hoặc Lark/Sheets; cơ chế chia Round-robin hay theo khu vực/ngành."
    },
    {
      "field": "Nguồn tra cứu thông tin doanh nghiệp",
      "detail": "API tra cứu Mã số thuế công khai, tên miền email doanh nghiệp và website công ty."
    }
  ],
  "workflowSteps": [
    {
      "stepTitle": "Tiếp nhận, chuẩn hóa và kiểm tra trùng lặp trong CRM",
      "actions": [
        "Nhận webhook Lead mới, chuẩn hóa SĐT về dạng 0xxxxxxxxx, chuyển email về chữ thường và tách tên miền email (loại trừ gmail.com, yahoo.com).",
        "Tìm kiếm trong CRM theo SĐT hoặc Email hoặc MST; nếu đã tồn tại thì cập nhật thêm ghi chú hoạt động mới cho Sales đang phụ trách thay vì tạo Lead mới."
      ]
    },
    {
      "stepTitle": "Làm giàu dữ liệu doanh nghiệp từ nguồn công khai",
      "actions": [
        "Nếu có MST hoặc tên công ty: tra cứu thông tin đăng ký doanh nghiệp công khai (Tên pháp nhân, Địa chỉ, Ngành nghề chính, Trạng thái hoạt động).",
        "Nếu có website/tên miền doanh nghiệp: tóm tắt nhanh lĩnh vực hoạt động và sản phẩm dịch vụ từ trang chủ/giới thiệu bằng AI."
      ]
    },
    {
      "stepTitle": "Chấm điểm Lead (Lead Scoring) dựa trên Fit + Intent",
      "actions": [
        "Chấm điểm Fit theo mức độ khớp ICP (đúng ngành +30, có email công ty +15, đúng khu vực +15, quy mô phù hợp +20).",
        "Chấm điểm Intent theo hành vi điền form (chọn gói doanh nghiệp +20, để lại ghi chú nhu cầu cụ thể +10) và phân hạng A/B/C."
      ]
    },
    {
      "stepTitle": "Đẩy vào CRM và phân bổ tự động (Lead Routing)",
      "actions": [
        "Tạo Deal/Lead trên CRM với đầy đủ thông tin đã làm giàu kèm tóm tắt 3 gạch đầu dòng giúp Sales nắm bối cảnh ngay.",
        "Phân bổ cho Sales theo quy tắc (Hạng A giao ngay cho Senior Sales theo vòng tròn Round-robin; Hạng C đưa vào chuỗi Email nuôi dưỡng tự động)."
      ]
    },
    {
      "stepTitle": "Thông báo tức thì và đo SLA tiếp nhận của Sales",
      "actions": [
        "Gửi tin nhắn Slack/Telegram/Zalo gắn thẻ Sales phụ trách kèm nút bấm mở thẳng hồ sơ CRM.",
        "Theo dõi nếu sau 30 phút Lead hạng A chưa chuyển trạng thái 'Đã liên hệ' thì nhắc lại hoặc điều chuyển cho người khác."
      ]
    }
  ],
  "rules": [
    "Lead_Score = Fit_Score (0-70 điểm) + Intent_Score (0-30 điểm); Hạng A >= 75 điểm, Hạng B: 45-74 điểm, Hạng C < 45 điểm.",
    "Quy tắc chống trùng: Match(Normalized_Phone) OR Match(Lowercase_Email) -> Update Activity, DO NOT Create Duplicate.",
    "Bảo vệ nguồn dữ liệu: Không gọi scrape trái phép các mạng xã hội có điều khoản cấm thu thập tự động; ưu tiên tra cứu MST công khai và website doanh nghiệp."
  ],
  "pitfalls": [
    "Không chuẩn hóa SĐT (+84 vs 0) trước khi tìm trùng khiến cùng một khách hàng tạo ra 2-3 hồ sơ khác nhau trên CRM.",
    "Gửi Lead rác (spam, SĐT giả) thẳng vào nhóm Sales làm giảm uy tín hệ thống và khiến Sales bỏ qua cảnh báo.",
    "Làm giàu thông tin quá chậm (> 5 phút) làm lỡ thời điểm vàng gọi lại khi khách hàng vừa điền form xong."
  ],
  "checklist": [
    "Luồng chuẩn hóa dữ liệu đầu vào và kiểm tra trùng đa khóa trên CRM.",
    "Module làm giàu thông tin doanh nghiệp từ MST công khai và website.",
    "Bảng công thức chấm điểm Lead Scoring (Fit + Intent) theo ICP công ty.",
    "Cơ chế phân bổ Lead tự động (Round-robin/Territory) kèm cảnh báo SLA phản hồi."
  ]
};

export function createInputTemplate(): Record<string, string> {
  const template: Record<string, string> = {};
  for (const item of SKILL_SPEC.inputsRequired) {
    template[item.field] = "";
  }
  return template;
}

export function validateSkillInput(payload: Record<string, unknown>): ValidationSummary {
  const presentFields: string[] = [];
  const missingFields: string[] = [];
  for (const item of SKILL_SPEC.inputsRequired) {
    const raw = payload[item.field];
    const hasValue = raw !== undefined && raw !== null && String(raw).trim().length > 0;
    if (hasValue) presentFields.push(item.field);
    else missingFields.push(item.field);
  }
  const total = SKILL_SPEC.inputsRequired.length;
  const readinessPercent = total > 0 ? Math.round((presentFields.length / total) * 1000) / 10 : 100;
  return { slug: SKILL_SPEC.slug, ready: missingFields.length === 0, readinessPercent, presentFields, missingFields };
}

function runCli(): void {
  const args = process.argv.slice(2);
  if (args.includes("--checklist")) {
    console.log(SKILL_SPEC.checklist.map((item, idx) => `${idx + 1}. [ ] ${item}`).join("\n"));
    return;
  }
  const tplIdx = args.indexOf("--template");
  if (tplIdx !== -1 && args[tplIdx + 1]) {
    const outPath = path.resolve(args[tplIdx + 1]);
    fs.writeFileSync(outPath, JSON.stringify(createInputTemplate(), null, 2) + "\n", "utf8");
    console.log("Wrote template:", outPath);
    return;
  }
  const valIdx = args.indexOf("--validate");
  if (valIdx !== -1 && args[valIdx + 1]) {
    const parsed = JSON.parse(fs.readFileSync(path.resolve(args[valIdx + 1]), "utf8")) as Record<string, unknown>;
    const result = validateSkillInput(parsed);
    console.log(JSON.stringify(result, null, 2));
    if (!result.ready) process.exitCode = 2;
    return;
  }
  console.log(JSON.stringify({
    id: SKILL_SPEC.id,
    slug: SKILL_SPEC.slug,
    title: SKILL_SPEC.title,
    category: SKILL_SPEC.category,
    inputs: SKILL_SPEC.inputsRequired.map((x) => x.field),
  }, null, 2));
}

if (process.argv[1] && process.argv[1].endsWith("skill_runner.ts")) {
  runCli();
}
