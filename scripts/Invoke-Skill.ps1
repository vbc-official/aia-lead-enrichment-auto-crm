<#
.SYNOPSIS
PowerShell runner for standalone skill repository aia-lead-enrichment-auto-crm.
#>
[CmdletBinding()]
param(
    [ValidateSet('Info', 'Checklist', 'Template', 'Validate', 'InstallLocal')]
    [string]$Mode = 'Info',
    [string]$Path = '',
    [string]$TargetDir = '.agents/skills/aia-lead-enrichment-auto-crm'
)

$ErrorActionPreference = 'Stop'
$SkillId = '463'
$SkillSlug = 'aia-lead-enrichment-auto-crm'
$RepoUrl = 'https://github.com/vbc-official/aia-lead-enrichment-auto-crm.git'

$RequiredInputs = @(
    @{ Field = 'Nguồn tiếp nhận Lead đầu vào'; Detail = 'Landing page, Facebook Lead Ads, Zalo Form hoặc Webhook từ website.' },
    @{ Field = 'Tiêu chí khách hàng lý tưởng (ICP)'; Detail = 'Ngành nghề mục tiêu, khu vực địa lý, quy mô nhân sự/vốn, chức danh người liên hệ.' },
    @{ Field = 'CRM đích & Quy tắc chia Lead'; Detail = 'HubSpot, Pipedrive, Zoho, Bitrix24 hoặc Lark/Sheets; cơ chế chia Round-robin hay theo khu vực/ngành.' },
    @{ Field = 'Nguồn tra cứu thông tin doanh nghiệp'; Detail = 'API tra cứu Mã số thuế công khai, tên miền email doanh nghiệp và website công ty.' }
)
$Checklist = @(
    'Luồng chuẩn hóa dữ liệu đầu vào và kiểm tra trùng đa khóa trên CRM.',
    'Module làm giàu thông tin doanh nghiệp từ MST công khai và website.',
    'Bảng công thức chấm điểm Lead Scoring (Fit + Intent) theo ICP công ty.',
    'Cơ chế phân bổ Lead tự động (Round-robin/Territory) kèm cảnh báo SLA phản hồi.'
)

switch ($Mode) {
    'Info' {
        [PSCustomObject]@{
            Id = $SkillId
            Slug = $SkillSlug
            Title = 'Tự động làm giàu thông tin khách hàng tiềm năng và đẩy vào CRM'
            Category = 'AI Agent, Tự động hóa & BI Dữ liệu'
            RequiredInputs = $RequiredInputs.Count
            ChecklistItems = $Checklist.Count
            CloneCommand = "git clone $RepoUrl $TargetDir"
        } | Format-List
    }
    'Checklist' {
        for ($i = 0; $i -lt $Checklist.Count; $i++) {
            Write-Output ("{0}. [ ] {1}" -f ($i + 1), $Checklist[$i])
        }
    }
    'Template' {
        $outPath = if ($Path) { $Path } else { "$SkillSlug-input.json" }
        $tpl = [ordered]@{}
        foreach ($item in $RequiredInputs) { $tpl[$item.Field] = '' }
        $tpl | ConvertTo-Json -Depth 4 | Set-Content -Path $outPath -Encoding UTF8
        Write-Output "Created template at $outPath"
    }
    'Validate' {
        if (-not $Path -or -not (Test-Path $Path)) { throw "Provide an existing JSON file via -Path." }
        $payload = Get-Content -Path $Path -Raw -Encoding UTF8 | ConvertFrom-Json
        $missing = @()
        $present = @()
        foreach ($item in $RequiredInputs) {
            $f = $item.Field
            $val = $payload.$f
            if ($null -eq $val -or [string]::IsNullOrWhiteSpace([string]$val)) { $missing += $f } else { $present += $f }
        }
        [PSCustomObject]@{ Skill = $SkillSlug; Ready = ($missing.Count -eq 0); Present = $present; Missing = $missing } | ConvertTo-Json -Depth 4
        if ($missing.Count -gt 0) { exit 2 }
    }
    'InstallLocal' {
        git clone $RepoUrl $TargetDir
    }
}
