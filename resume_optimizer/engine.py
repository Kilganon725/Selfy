from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
import re
from typing import Iterable


STOPWORDS = {
    "a",
    "an",
    "and",
    "are",
    "as",
    "at",
    "be",
    "by",
    "for",
    "from",
    "in",
    "into",
    "is",
    "of",
    "on",
    "or",
    "that",
    "the",
    "to",
    "with",
    "you",
    "your",
    "we",
    "our",
    "will",
    "can",
    "have",
    "has",
    "using",
    "use",
    "responsible",
    "experience",
    "looking",
    "build",
    "built",
    "strong",
    "skills",
    "skill",
}

KNOWN_KEYWORDS = [
    "Python",
    "Java",
    "JavaScript",
    "TypeScript",
    "React",
    "Vue",
    "Node",
    "SQL",
    "MySQL",
    "PostgreSQL",
    "MongoDB",
    "Redis",
    "AWS",
    "GCP",
    "Azure",
    "Docker",
    "Kubernetes",
    "Terraform",
    "Git",
    "CI/CD",
    "REST API",
    "GraphQL",
    "FastAPI",
    "Flask",
    "Django",
    "Machine Learning",
    "Data Analysis",
    "Product Strategy",
    "Growth",
    "运营",
    "增长",
    "数据分析",
    "项目管理",
    "用户研究",
    "内容策划",
    "商业分析",
    "B端",
    "C端",
]

ACTION_VERBS = [
    "主导",
    "推动",
    "设计",
    "搭建",
    "优化",
    "交付",
    "协同",
    "分析",
    "落地",
]


@dataclass
class ResumeInput:
    full_name: str
    email: str
    phone: str
    location: str
    target_role: str
    target_company: str
    summary_seed: str
    job_description: str
    experience: list[str]
    projects: list[str]
    skills: list[str]
    education: str


DEFAULT_SUGGESTIONS = [
    "优先保留带数字结果、时间范围、业务对象的经历描述。",
    "如果岗位 JD 出现高频关键词，尽量在技能和经历中自然覆盖。",
    "不要补写不存在的数据或业绩，当前工具只做表达优化，不应替代事实核验。",
]


def normalize_lines(raw: str) -> list[str]:
    return [line.strip("•- \t") for line in raw.splitlines() if line.strip()]


def normalize_tags(raw: str) -> list[str]:
    items = re.split(r"[,，/|]+", raw)
    return [item.strip() for item in items if item.strip()]


def parse_resume_input(payload: dict) -> ResumeInput:
    return ResumeInput(
        full_name=payload.get("full_name", "").strip(),
        email=payload.get("email", "").strip(),
        phone=payload.get("phone", "").strip(),
        location=payload.get("location", "").strip(),
        target_role=payload.get("target_role", "").strip(),
        target_company=payload.get("target_company", "").strip(),
        summary_seed=payload.get("summary_seed", "").strip(),
        job_description=payload.get("job_description", "").strip(),
        experience=normalize_lines(payload.get("experience", "")),
        projects=normalize_lines(payload.get("projects", "")),
        skills=normalize_tags(payload.get("skills", "")),
        education=payload.get("education", "").strip(),
    )


def keyword_in_text(keyword: str, text: str) -> bool:
    if re.search(r"[\u4e00-\u9fff]", keyword):
        return keyword.lower() in text

    escaped = re.escape(keyword.lower())
    pattern = rf"(?<![a-z]){escaped}(?![a-z])"
    return bool(re.search(pattern, text))


def extract_keywords(job_description: str, skills: Iterable[str]) -> list[str]:
    text = job_description.lower()
    hits = []

    for keyword in KNOWN_KEYWORDS:
        if keyword_in_text(keyword, text):
            hits.append(keyword)

    for skill in skills:
        normalized = skill.strip()
        if normalized and keyword_in_text(normalized, text):
            hits.append(normalized)

    tokens = re.findall(r"[a-zA-Z][a-zA-Z+/.-]{2,}", text)
    token_counts = Counter(token for token in tokens if token not in STOPWORDS)

    extra = [
        token.upper() if token.isupper() else token.title()
        for token, count in token_counts.most_common(10)
        if count >= 2
    ]
    hits.extend(extra)

    deduped = []
    seen = set()
    for item in hits:
        key = item.lower()
        if key not in seen:
            seen.add(key)
            deduped.append(item)
    return deduped[:12]


def choose_action_verb(text: str) -> str:
    index = sum(ord(char) for char in text) % len(ACTION_VERBS)
    return ACTION_VERBS[index]


def improve_bullet(bullet: str, keywords: list[str]) -> str:
    if not bullet:
        return ""

    sentence = bullet.rstrip("。.! ")
    if not any(sentence.startswith(verb) for verb in ACTION_VERBS):
        sentence = f"{choose_action_verb(sentence)}：{sentence}"

    matched_keywords = [
        keyword for keyword in keywords
        if keyword_in_text(keyword, sentence.lower())
    ]

    keyword_suffix = ""
    if matched_keywords:
        keyword_suffix = f"，突出 {matched_keywords[0]} 相关能力"

    if re.search(r"\d", sentence):
        impact_suffix = "，结果清晰可量化"
    else:
        impact_suffix = "，强调执行路径与业务结果"

    return f"{sentence}{keyword_suffix}{impact_suffix}。"


def build_summary(data: ResumeInput, keywords: list[str]) -> str:
    focus = "、".join(keywords[:3]) if keywords else "业务理解、协作推进、结果交付"
    base = data.summary_seed.strip()
    if base:
        return (
            f"{data.target_role}方向候选人，{base}，能够围绕 {focus} "
            "快速梳理岗位重点并输出结构化成果。"
        )

    experience_hint = "具备清晰的问题拆解与落地能力"
    if data.experience:
        experience_hint = "有真实项目与经历沉淀，擅长把经验改写成面向岗位的价值表达"

    company_hint = f"面向 {data.target_company} 的岗位需求，" if data.target_company else ""
    return (
        f"{company_hint}申请 {data.target_role}，{experience_hint}，"
        f"重点突出 {focus}，适合用于简历开头的职业概述。"
    )


def build_markdown(
    data: ResumeInput,
    summary: str,
    experience: list[str],
    projects: list[str],
    keywords: list[str],
) -> str:
    lines = [
        f"# {data.full_name or '你的名字'}",
        "",
        "## 联系方式",
        f"- 邮箱：{data.email or 'your@email.com'}",
        f"- 电话：{data.phone or '未填写'}",
        f"- 地点：{data.location or '未填写'}",
        "",
        "## 求职方向",
        f"- 目标岗位：{data.target_role or '未填写'}",
    ]

    if data.target_company:
        lines.append(f"- 目标公司：{data.target_company}")

    lines.extend([
        "",
        "## 职业概述",
        summary,
        "",
        "## 核心技能",
    ])

    skills = data.skills or keywords or ["请补充核心技能"]
    for skill in skills:
        lines.append(f"- {skill}")

    lines.extend([
        "",
        "## 重点经历",
    ])

    for item in experience or ["请补充你的项目或工作经历"]:
        lines.append(f"- {item}")

    if projects:
        lines.extend([
            "",
            "## 项目补充",
        ])
        for item in projects:
            lines.append(f"- {item}")

    if data.education:
        lines.extend([
            "",
            "## 教育经历",
            data.education,
        ])

    return "\n".join(lines).strip() + "\n"


def finalize_resume_result(
    data: ResumeInput,
    summary: str,
    keywords: list[str],
    experience: list[str],
    projects: list[str],
    suggestions: list[str] | None = None,
    *,
    mode_used: str,
    notices: list[str] | None = None,
    model: str | None = None,
) -> dict:
    markdown = build_markdown(
        data=data,
        summary=summary,
        experience=experience,
        projects=projects,
        keywords=keywords,
    )

    return {
        "summary": summary,
        "keywords": keywords,
        "experience": experience,
        "projects": projects,
        "markdown": markdown,
        "suggestions": suggestions or DEFAULT_SUGGESTIONS,
        "mode_used": mode_used,
        "notices": notices or [],
        "model": model,
    }


def optimize_resume_data(data: ResumeInput) -> dict:
    keywords = extract_keywords(data.job_description, data.skills)
    improved_experience = [improve_bullet(item, keywords) for item in data.experience]
    improved_projects = [improve_bullet(item, keywords) for item in data.projects]
    summary = build_summary(data, keywords)

    return finalize_resume_result(
        data=data,
        summary=summary,
        keywords=keywords,
        experience=improved_experience,
        projects=improved_projects,
        mode_used="rule",
    )


def optimize_resume(payload: dict) -> dict:
    return optimize_resume_data(parse_resume_input(payload))
