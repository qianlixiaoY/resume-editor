from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator


def default_resume_data() -> dict[str, Any]:
    return {
        "fullName": "张三",
        "title": "全栈 / 前端工程师",
        "email": "zhang@example.com",
        "phone": "138-0000-0000",
        "location": "北京",
        "summary": "简要介绍你的技术栈与目标岗位，一两句话即可。",
        "skills": ["Vue 3", "TypeScript", "Python", "FastAPI"],
        "experiences": [
            {
                "company": "示例科技",
                "role": "高级前端工程师",
                "period": "2022.01 - 至今",
                "description": "负责 B 端管理后台与组件库。",
            }
        ],
        "education": [
            {
                "school": "某大学",
                "degree": "本科 · 计算机",
                "period": "2014 - 2018",
            }
        ],
    }


def default_resume_html() -> str:
    # Keep this simple and editor-friendly: semantic blocks and minimal inline styles.
    return """<div class="doc">
  <div class="header" data-module-id="basic">
    <div class="name" data-placeholder="姓名" contenteditable="true">Yuan, Helan</div>
    <div class="tagline" data-placeholder="一句话介绍自己，或者写下你的职业目标" contenteditable="true">一句话介绍自己，或者写下你的职业目标</div>
    <div class="meta" contenteditable="true">北京市 ｜ 工作年限：6-7年 ｜ 15111336384 ｜ m15111336384@163.com</div>
  </div>

  <div class="section" data-module-id="intent">
    <div class="section-title" contenteditable="true">求职意向</div>
    <div class="section-body">
      <div class="kv" contenteditable="true">求职公司/岗位：前端工程师　　期望城市：北京　　1个月内到岗</div>
    </div>
  </div>

  <div class="section" data-module-id="education">
    <div class="section-title" contenteditable="true">教育背景</div>
    <div class="section-body">
      <div class="row" contenteditable="true">
        <span>2015年9月-2019年7月</span>
        <span>湖南大学</span>
        <span>计算机科学与技术 本科</span>
      </div>
      <div class="p" contenteditable="true">尽量精炼：突出成绩、排名、奖项或关键课程（如：GPA 3.7/4，GRE 324）。</div>
    </div>
  </div>

  <div class="section" data-module-id="experience">
    <div class="section-title" contenteditable="true">工作经验</div>
    <div class="section-body">
      <div class="exp">
        <div class="row" contenteditable="true"><b>2025.9-至今</b>　北京某公司（美国）　高级前端开发</div>
        <ul contenteditable="true">
          <li>用一两句话概括业务与影响。</li>
          <li>突出结果：指标、规模、成本、稳定性、性能。</li>
        </ul>
      </div>
      <div class="exp">
        <div class="row" contenteditable="true"><b>2019.9-2025.9</b>　花旗金融信息服务有限公司　高级前端开发</div>
        <ul contenteditable="true">
          <li>负责某系统从 0 到 1 的业务落地，推动工程化与组件化。</li>
          <li>组织 Code Review，完善规范与质量门禁。</li>
        </ul>
      </div>
    </div>
  </div>
</div>"""


class UserCreate(BaseModel):
    username: str = Field(min_length=2, max_length=64)
    password: str = Field(min_length=6, max_length=128)

    @field_validator("username")
    @classmethod
    def strip_username(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("username required")
        return v


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str


class ResumeOut(BaseModel):
    html: str

    @field_validator("html", mode="before")
    @classmethod
    def ensure_html(cls, v: Any) -> str:
        if v is None:
            return default_resume_html()
        return str(v)


class ResumeUpdate(BaseModel):
    html: str = Field(min_length=1)
