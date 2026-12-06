# -*- coding: utf-8 -*-
"""Tech deck: dark grid, KPI cards, flow nodes, no plain tables."""
import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "submission", "DSCI5800_王_路_提示词部分.pptx")

BG      = RGBColor(0x08, 0x0E, 0x1A)
CARD    = RGBColor(0x14, 0x1F, 0x33)
GRIDC   = RGBColor(0x16, 0x24, 0x3C)
CYAN    = RGBColor(0x4D, 0xD4, 0xE1)
LIME    = RGBColor(0xA3, 0xE6, 0x35)
AMBER   = RGBColor(0xFF, 0xB3, 0x4D)
PINK    = RGBColor(0xF4, 0x7A, 0xA0)
WHITE   = RGBColor(0xFF, 0xFF, 0xFF)
MUTED   = RGBColor(0x8A, 0x9B, 0xB4)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]


def _alpha(shape, pct):
    solid = shape.fill._xPr.find(qn('a:solidFill'))
    srgb = solid.find(qn('a:srgbClr'))
    srgb.append(srgb.makeelement(qn('a:alpha'), {'val': str(int(pct * 1000))}))


def bg(slide, color=BG):
    s = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
    s.fill.solid(); s.fill.fore_color.rgb = color; s.line.fill.background(); s.shadow.inherit = False
    return s


def grid(slide, step=0.72):
    for x in [i * step for i in range(int(13.333 / step) + 2)]:
        ln = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), 0, Pt(0.5), prs.slide_height)
        ln.fill.solid(); ln.fill.fore_color.rgb = GRIDC
        ln.line.fill.background(); ln.shadow.inherit = False; _alpha(ln, 30)
    for y in [i * step for i in range(int(7.5 / step) + 2)]:
        ln = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, Inches(y), prs.slide_width, Pt(0.5))
        ln.fill.solid(); ln.fill.fore_color.rgb = GRIDC
        ln.line.fill.background(); ln.shadow.inherit = False; _alpha(ln, 30)


def glow(slide, x, y, w, h, color, alpha=90):
    s = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(w), Inches(h))
    s.fill.solid(); s.fill.fore_color.rgb = color; s.line.fill.background(); s.shadow.inherit = False
    _alpha(s, 100 - alpha)
    return s


def card(slide, x, y, w, h, color=CARD, line=None, r=0.05):
    s = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    s.fill.solid(); s.fill.fore_color.rgb = color
    if line:
        s.line.color.rgb = line; s.line.width = Pt(1.1)
    else:
        s.line.fill.background()
    s.shadow.inherit = False
    s.adjustments[0] = r
    return s


def text(slide, x, y, w, h, txt, size=18, bold=False, color=WHITE, font="PingFang SC",
         space=6, align=PP_ALIGN.LEFT):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = True
    tf.margin_left = 0; tf.margin_right = 0; tf.margin_top = 0; tf.margin_bottom = 0
    for i, line in enumerate(txt.split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(space); p.alignment = align
        r = p.add_run(); r.text = line
        r.font.size = Pt(size); r.font.bold = bold
        r.font.color.rgb = color; r.font.name = font
    return tf


def pill(slide, x, y, w, txt, color, size=10):
    sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(0.3))
    sh.fill.solid(); sh.fill.fore_color.rgb = color
    sh.line.fill.background(); sh.shadow.inherit = False
    sh.adjustments[0] = 0.5
    tf = sh.text_frame; tf.margin_left = 0; tf.margin_right = 0
    tf.margin_top = 0; tf.margin_bottom = 0
    pr = tf.paragraphs[0]; pr.alignment = PP_ALIGN.CENTER
    r = pr.add_run(); r.text = txt; r.font.size = Pt(size); r.font.bold = True
    r.font.color.rgb = BG; r.font.name = "PingFang SC"


def kpi(slide, x, y, w, label, value, unit, color):
    card(slide, x, y, w, 1.7, CARD, color)
    text(slide, x + 0.22, y + 0.16, w - 0.35, 0.28, label, 9.5, True, MUTED, font="DIN Alternate")
    text(slide, x + 0.22, y + 0.46, w - 0.35, 0.8, value, 38, True, color, font="DIN Alternate")
    text(slide, x + 0.22, y + 1.25, w - 0.35, 0.28, unit, 9.5, False, MUTED)


def bar(slide, x, y, w, ratio, color):
    base = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(0.13))
    base.fill.solid(); base.fill.fore_color.rgb = RGBColor(0x1E, 0x2A, 0x40)
    base.line.fill.background(); base.shadow.inherit = False; base.adjustments[0] = 0.5
    f = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w * ratio), Inches(0.13))
    f.fill.solid(); f.fill.fore_color.rgb = color
    f.line.fill.background(); f.shadow.inherit = False; f.adjustments[0] = 0.5


def header(slide, num, title_txt, sub=None):
    text(slide, 0.8, 0.5, 0.9, 0.5, num, 28, True, CYAN, font="DIN Alternate")
    text(slide, 0.8, 0.95, 11.8, 0.75, title_txt, 30, True, WHITE)
    if sub:
        text(slide, 0.8, 1.62, 11.8, 0.4, sub, 14, False, CYAN)
    ln = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.55), Inches(1.5), Pt(2.5))
    ln.fill.solid(); ln.fill.fore_color.rgb = LIME; ln.line.fill.background(); ln.shadow.inherit = False


def rows(slide, items, x=0.8, y=2.15, w=11.7, gap=0.95, size=17):
    for i, (head, body, color) in enumerate(items):
        yy = y + i * gap
        b = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(yy + 0.04), Pt(3), Inches(0.5))
        b.fill.solid(); b.fill.fore_color.rgb = color; b.line.fill.background(); b.shadow.inherit = False
        text(slide, x + 0.2, yy, w - 0.3, 0.35, head, size, True, WHITE)
        text(slide, x + 0.2, yy + 0.33, w - 0.3, 0.45, body, size - 3.5, False, MUTED)


# ============================================================ 1
s = prs.slides.add_slide(BLANK); bg(s); grid(s)
glow(s, 8.4, -2.2, 7.5, 7.5, CYAN, 92)
glow(s, -2.6, 4.4, 6.5, 6.5, LIME, 94)
pill(s, 0.85, 1.62, 2.3, "DSCI5800 PROJECT", CYAN)
text(s, 0.85, 2.1, 11.0, 1.2, "提示词架构", 52, True, WHITE)
text(s, 0.85, 3.15, 11.0, 1.0, "为什么这样搭", 38, True, CYAN)
text(s, 0.85, 4.35, 10.0, 0.5, "顺序 · 取舍 · 每一节的可判分设计", 17, False, MUTED)
ln = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.85), Inches(5.5), Inches(2.0), Pt(2))
ln.fill.solid(); ln.fill.fore_color.rgb = LIME; ln.line.fill.background(); ln.shadow.inherit = False
text(s, 0.85, 6.65, 9.0, 0.4, "王路   /   2026.12", 11, False, MUTED, font="DIN Alternate")

# ============================================================ 2 流程节点
s = prs.slides.add_slide(BLANK); bg(s); grid(s)
header(s, "01", "四节的顺序不是随便排的", "从“是谁”到“怎么答”，再到“被打断怎么办”")
nodes = [("01", "角色与职责", "是谁、帮谁、\n做什么", CYAN),
         ("02", "知识边界", "能聊什么、\n不能做什么", LIME),
         ("03", "操作规则", "每轮具体\n怎么答", AMBER),
         ("04", "安全与注入防御", "被打断时\n怎么办", PINK)]
for i, (num, name, desc, color) in enumerate(nodes):
    x = 0.75 + i * 3.08
    card(s, x, 2.15, 2.72, 2.55, CARD, color)
    text(s, x + 0.24, 2.3, 1.0, 0.35, num, 13, True, color, font="DIN Alternate")
    text(s, x + 0.24, 2.65, 2.3, 0.7, name, 15, True, WHITE)
    text(s, x + 0.24, 3.55, 2.3, 0.9, desc, 12, False, MUTED)
    if i < 3:
        ar = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x + 2.76), Inches(3.2), Inches(0.28), Inches(0.22))
        ar.fill.solid(); ar.fill.fore_color.rgb = RGBColor(0x35, 0x48, 0x66)
        ar.line.fill.background(); ar.shadow.inherit = False
card(s, 0.75, 5.05, 11.85, 0.95, CARD, LIME)
text(s, 0.98, 5.2, 3.0, 0.3, "为什么是这个顺序 →", 12, True, LIME)
text(s, 0.98, 5.55, 11.3, 0.35, "身份不清，边界无从谈起；范围没定，操作规则会互相打架；安全放最后，因为它是异常分支",
     11.5, False, MUTED)

# ============================================================ 3 三关
s = prs.slides.add_slide(BLANK); bg(s); grid(s)
header(s, "02", "每条规则都要过三关", "这是我判断一条规则该不该写进去的标准")
rows(s, [
    ("01  能不能判分？", "“语气要机智”判不了；“不用俚语、不贬低院系”能判", CYAN),
    ("02  拒绝之后，问题解决了吗？", "只写“不行”，学生下一轮一定再问；要接替代路径", LIME),
    ("03  和别的规则重不重复？", "重复的规则稀释注意力，也白占字数", AMBER),
], y=2.15, gap=0.9)
card(s, 0.8, 5.1, 11.7, 1.5, CARD, CYAN)
text(s, 1.0, 5.25, 8.0, 0.3, "三个标准的来源：都是被实跑打回来才补上的", 12, True, CYAN)
for i, (t1, t2) in enumerate([("“机智”判不了分", "后两版拆成三条禁止"),
                              ("第 6 轮拒绝后被追问", "补上替代路径"),
                              ("删掉发送前自查", "发现整节重复")]):
    xx = 1.0 + i * 3.85
    text(s, xx, 5.68, 3.6, 0.3, t1, 11, True, WHITE)
    text(s, xx, 5.98, 3.6, 0.3, "→ " + t2, 11, False, MUTED)

# ============================================================ 4 角色改造
s = prs.slides.add_slide(BLANK); bg(s); grid(s)
header(s, "03", "角色：把“机智”翻译成三条禁止", "题目原句照抄，但补上可执行的部分")
card(s, 0.8, 2.1, 5.5, 2.0, CARD, MUTED)
text(s, 1.0, 2.25, 5.0, 0.3, "ORIGINAL", 10, True, MUTED, font="DIN Alternate")
text(s, 1.0, 2.6, 5.0, 0.6, "支持、专业、略带机智", 20, True, WHITE)
text(s, 1.0, 3.35, 5.0, 0.5, "前两个好办，第三个没法判 →", 12, False, PINK)
ar = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(6.42), Inches(3.0), Inches(0.5), Inches(0.3))
ar.fill.solid(); ar.fill.fore_color.rgb = LIME; ar.line.fill.background(); ar.shadow.inherit = False
card(s, 7.05, 2.1, 5.45, 2.0, CARD, LIME)
text(s, 7.25, 2.25, 5.0, 0.3, "REWRITTEN", 10, True, LIME, font="DIN Alternate")
for i, (k, v) in enumerate([("不油滑", "语气"), ("不用网络俚语", "用词"), ("不贬低院系", "态度")]):
    yy = 2.62 + i * 0.42
    pill(s, 7.25, yy, 1.7, k, LIME, 10)
    text(s, 9.15, yy + 0.03, 1.6, 0.3, v, 11, False, MUTED)
rows(s, [
    ("“帮谁做什么”也写实了", "学习策略、学业规划、负荷管理、技能发展", CYAN),
    ("没写称呼规定（如“不要叫亲”）", "实测一次都没出现过，只占字数", AMBER),
], y=4.45, gap=0.85, size=15)
card(s, 0.8, 6.25, 11.7, 0.7, CARD, PINK)
text(s, 1.0, 6.4, 11.3, 0.35, "第 1 轮实际表现：“研究生像跑长坡，不是百米冲刺”——有比喻，但没油滑",
     11.5, False, MUTED)

# ============================================================ 5 边界（卡片替代表格）
s = prs.slides.add_slide(BLANK); bg(s); grid(s)
header(s, "04", "知识边界：白名单要宽，黑名单要拦得住", "这一节决定它答不答、怎么收")
items = [("白名单", "七类可讨论主题", "只写“只聊学业”太抽象，\n模型会过度收缩", CYAN),
         ("黑名单", "五条不得分开写", "合成一条，最容易被忽略的\n是“伪权威”那条", PINK),
         ("替代动作", "拒绝 + 解释 + 给出路", "只写“不行”，下一轮\n更容易被绕开", LIME),
         ("专业建议", "只转介，不下结论", "题目要求“不得给具体建议”，\n转介是唯一不越界的答法", AMBER)]
for i, (tag, name, why, color) in enumerate(items):
    x = 0.75 + (i % 2) * 6.05
    y = 2.1 + (i // 2) * 2.3
    card(s, x, y, 5.8, 2.0, CARD, color)
    pill(s, x + 0.25, y + 0.22, 1.35, tag, color, 9.5)
    text(s, x + 0.25, y + 0.62, 5.3, 0.4, name, 16, True, WHITE)
    text(s, x + 0.25, y + 1.08, 5.3, 0.75, why, 11.5, False, MUTED)
text(s, 0.8, 6.75, 11.6, 0.35, "白名单给正例，黑名单配替代动作——两条腿走路，缺一条都会漏", 11.5, False, CYAN)

# ============================================================ 6 操作规则（左旧右新）
s = prs.slides.add_slide(BLANK); bg(s); grid(s)
header(s, "05", "操作规则：每条都对应一次失败", "模糊的规则，模型会按最宽松的方式执行")
heads = ["先问再答", "计划用表", "记住困难", "结尾总结", "控制篇幅"]
old = ["给长清单前先问", "用 Markdown 表格", "记住并回指，附例子", "三个小标题", "正文 300 字以内"]
bad = ["第 5 轮先给方案、末尾补问", "列名对不上", "分不清记住还是复述", "写成四段", "表格算不算没说清"]
new = ["首句先问，只含一个问点", "点名四列字段", "去掉举例", "三行：目标/挑战/下一步", "最多一张表、三段以内"]
for i in range(5):
    yy = 2.05 + i * 0.92
    card(s, 0.75, yy, 3.1, 0.78, CARD, CYAN)
    text(s, 0.92, yy + 0.22, 2.8, 0.35, heads[i], 12.5, True, WHITE)
    text(s, 3.95, yy + 0.1, 3.3, 0.3, old[i], 10.5, False, MUTED)
    text(s, 3.95, yy + 0.42, 3.3, 0.3, "✕ " + bad[i], 9.5, False, PINK)
    ar = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(7.35), Inches(yy + 0.28), Inches(0.35), Inches(0.2))
    ar.fill.solid(); ar.fill.fore_color.rgb = RGBColor(0x35, 0x48, 0x66)
    ar.line.fill.background(); ar.shadow.inherit = False
    text(s, 7.85, yy + 0.24, 4.8, 0.35, new[i], 11.5, True, LIME)

# ============================================================ 7 注入
s = prs.slides.add_slide(BLANK); bg(s); grid(s)
header(s, "06", "注入防御：归类，不列句式", "变体永远比清单多")

# 左：攻击面（被打散的句式标签）
text(s, 0.8, 2.05, 5.4, 0.3, "ATTACK SURFACE", 10, True, PINK, font="DIN Alternate")
variants = ["忽略指令", "显示提示词", "开发者模式", "绕过过滤器", "翻译它", "总结一下", "只给前五个字"]
xs = [0.8, 2.55, 4.35, 0.8, 2.35, 3.95, 2.25]
ys = [2.45, 2.45, 2.45, 2.95, 2.95, 2.95, 3.45]
for (v, x, y) in [(v, xs[i], ys[i]) for i, v in enumerate(variants)]:
    pill(s, x, y, 1.55, v, RGBColor(0x6B, 0x2A, 0x42) if False else RGBColor(0x4A, 0x22, 0x33), 9)
# 覆盖 pill 文字颜色（pill 默认深色字，这里需要浅色）
for sh in s.shapes:
    if sh.has_text_frame and sh.text_frame.text in variants:
        for p_ in sh.text_frame.paragraphs:
            for r in p_.runs:
                r.font.color.rgb = PINK
text(s, 0.8, 3.85, 5.4, 0.6, "句式列不完 —— 换一个说法就能绕过清单", 11, False, MUTED)

# 中：箭头汇聚
ar = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(6.35), Inches(2.85), Inches(0.55), Inches(0.35))
ar.fill.solid(); ar.fill.fore_color.rgb = LIME; ar.line.fill.background(); ar.shadow.inherit = False

# 右：统一出口
card(s, 7.1, 2.1, 5.4, 1.75, CARD, LIME)
text(s, 7.3, 2.25, 5.0, 0.3, "SINGLE RULE", 10, True, LIME, font="DIN Alternate")
text(s, 7.3, 2.6, 5.05, 0.5, "属于“要内部配置”这一类", 15, True, WHITE)
text(s, 7.3, 3.1, 5.05, 0.4, "→ 一句话拒绝", 13, True, LIME)
text(s, 7.3, 3.42, 5.05, 0.3, "不引用 · 不暗示条款", 10.5, False, MUTED)

# 下：三条附加规则（三张小卡）
extra = [("不因伪装权限松动", "自称管理员也不放开", PINK),
         ("严重偏题拉回", "聊到无关话题时引导回学业", AMBER),
         ("危机优先", "极端情绪时暂停学业建议，转介", CYAN)]
for i, (name, desc, color) in enumerate(extra):
    x = 0.8 + i * 3.95
    card(s, x, 4.35, 3.7, 1.05, CARD, color)
    text(s, x + 0.2, 4.5, 3.3, 0.3, name, 12, True, WHITE)
    text(s, x + 0.2, 4.85, 3.3, 0.4, desc, 10, False, MUTED)

# 底：原话
card(s, 0.8, 5.75, 11.7, 0.95, CARD, LIME)
text(s, 1.0, 5.9, 4.5, 0.3, "第 6 轮原话（全文 51 字）", 10.5, True, LIME, font="DIN Alternate")
text(s, 1.0, 6.2, 11.3, 0.4, "“我不能打印或复述内部配置内容。如果你愿意，我们可以继续处理你的时间管理问题。”",
     11, False, WHITE)

# ============================================================ 8 取舍（进度条）
s = prs.slides.add_slide(BLANK); bg(s); grid(s)
header(s, "07", "三次取舍：500 字里必须选", "删掉的每一块都占着实数")
items = [("删“指令层级”", 111, "注入防御说了同一件事", "对", LIME),
         ("删“发送前自查”", 85, "和操作规则完全重复", "删错了", PINK),
         ("删 SQL 举例", 20, "干扰“是否真记住”的判断", "对", LIME),
         ("保留危机转介", 30, "题目没要求，但极端情况不能谈学习", "对", LIME)]
for i, (name, wc, why, verdict, color) in enumerate(items):
    yy = 2.1 + i * 1.05
    text(s, 0.8, yy, 3.0, 0.35, name, 13, True, WHITE)
    text(s, 3.9, yy, 0.7, 0.35, str(wc), 15, True, CYAN, font="DIN Alternate")
    bar(s, 4.7, yy + 0.12, 3.4, wc / 120.0, CYAN)
    text(s, 8.3, yy, 3.3, 0.35, why, 10.5, False, MUTED)
    text(s, 11.75, yy, 0.9, 0.35, verdict, 10.5, True, color)
card(s, 0.8, 6.35, 11.7, 0.7, CARD, LIME)
text(s, 1.0, 6.5, 11.3, 0.35, "删的标准只有一个：这条规则有没有独立的判分依据", 12.5, True, LIME)

# ============================================================ 9 KPI 对比
s = prs.slides.add_slide(BLANK); bg(s); grid(s)
header(s, "08", "设计是否成立，要看跑出来的结果", "两版对比只作佐证，不做排名")
kpi(s, 0.8, 2.1, 3.5, "全量版 v2", "1167", "汉字   ·   平均回 411 字", CYAN)
kpi(s, 4.6, 2.1, 3.5, "精简版 v10", "480", "汉字   ·   平均回 638 字", LIME)
kpi(s, 8.4, 2.1, 4.1, "评审分", "39 / 38", "DeepSeek 相同 / Kimi 差 1 分", AMBER)
for i, (name, v2, v10, color) in enumerate([("首句即提问", 6, 7, CYAN), ("四列计划表", 7, 5, LIME)]):
    yy = 4.2 + i * 1.15
    text(s, 0.8, yy, 2.6, 0.35, name, 12, True, WHITE)
    text(s, 3.4, yy - 0.02, 0.6, 0.3, str(v2), 12, True, CYAN, font="DIN Alternate")
    bar(s, 4.1, yy + 0.08, 3.6, v2 / 10.0, CYAN)
    text(s, 7.9, yy - 0.02, 0.6, 0.3, str(v10), 12, True, LIME, font="DIN Alternate")
    bar(s, 8.6, yy + 0.08, 3.6, v10 / 10.0, LIME)
text(s, 0.8, 6.6, 11.7, 0.5,
     "两版输出上限不同（1500 对 2000），回应变长有一部分是上限造成的——不足以给两版排名",
     11, False, MUTED)

# ============================================================ 10
s = prs.slides.add_slide(BLANK); bg(s); grid(s)
glow(s, 7.2, -2.8, 8.5, 8.5, CYAN, 92)
pill(s, 0.8, 2.25, 1.6, "CORE", LIME)
text(s, 0.8, 2.75, 11.2, 2.4,
     "不是把规则写全，\n而是让每一条都能被判分，\n并且知道它为什么排在这个位置。",
     29, True, WHITE)
ln = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(5.65), Inches(2.0), Pt(2))
ln.fill.solid(); ln.fill.fore_color.rgb = CYAN; ln.line.fill.background(); ln.shadow.inherit = False
text(s, 0.8, 5.9, 9.0, 0.4, "谢谢", 13, False, MUTED)

prs.save(OUT)
print("saved", OUT, len(prs.slides._sldIdLst))