#!/usr/bin/env bash
set -euo pipefail

SKILL_ID="463"
SKILL_SLUG="aia-lead-enrichment-auto-crm"
REPO_URL="https://github.com/vbc-official/aia-lead-enrichment-auto-crm.git"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

show_help() {
  cat <<EOF
Usage: bash scripts/quickstart.sh [--info | --inputs | --checklist | --template FILE | --validate FILE | --install DIR]
Skill: [${SKILL_ID}] ${SKILL_SLUG}
EOF
}

show_info() {
  printf 'Skill ID: %s\n' "${SKILL_ID}"
  printf 'Slug:     %s\n' "${SKILL_SLUG}"
  printf 'Repo:     %s\n' "${REPO_URL}"
}

show_inputs() {
  printf 'Required inputs for %s:\n' "${SKILL_SLUG}"
  printf '  - %s: %s\n' "Nguồn tiếp nhận Lead đầu vào" "Landing page, Facebook Lead Ads, Zalo Form hoặc Webhook từ website."
  printf '  - %s: %s\n' "Tiêu chí khách hàng lý tưởng (ICP)" "Ngành nghề mục tiêu, khu vực địa lý, quy mô nhân sự/vốn, chức danh người liên hệ."
  printf '  - %s: %s\n' "CRM đích & Quy tắc chia Lead" "HubSpot, Pipedrive, Zoho, Bitrix24 hoặc Lark/Sheets; cơ chế chia Round-robin hay theo khu vực/ngành."
  printf '  - %s: %s\n' "Nguồn tra cứu thông tin doanh nghiệp" "API tra cứu Mã số thuế công khai, tên miền email doanh nghiệp và website công ty."
}

show_checklist() {
  printf 'Verification checklist for %s:\n' "${SKILL_SLUG}"
  printf '%s\n' "1. [ ] Luồng chuẩn hóa dữ liệu đầu vào và kiểm tra trùng đa khóa trên CRM."
  printf '%s\n' "2. [ ] Module làm giàu thông tin doanh nghiệp từ MST công khai và website."
  printf '%s\n' "3. [ ] Bảng công thức chấm điểm Lead Scoring (Fit + Intent) theo ICP công ty."
  printf '%s\n' "4. [ ] Cơ chế phân bổ Lead tự động (Round-robin/Territory) kèm cảnh báo SLA phản hồi."
}

MODE="${1:---info}"
case "${MODE}" in
  --help|-h) show_help ;;
  --info) show_info ;;
  --inputs) show_inputs ;;
  --checklist) show_checklist ;;
  --template)
    OUT_FILE="${2:-input-template.json}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --template "${OUT_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --template "${OUT_FILE}"; fi
    ;;
  --validate)
    IN_FILE="${2:?Missing input JSON file path}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --validate "${IN_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --validate "${IN_FILE}"; fi
    ;;
  --install)
    TARGET_DIR="${2:-.agents/skills/${SKILL_SLUG}}"
    git clone "${REPO_URL}" "${TARGET_DIR}"
    ;;
  *)
    show_help
    exit 1
    ;;
esac
