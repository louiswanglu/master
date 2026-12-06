# -*- coding: utf-8 -*-
from pptx import Presentation
import sys
prs = Presentation(sys.argv[1])
notes = {
 1: "开场 10 秒：讲提示词架构为什么这样搭。",
 2: "1 分半：四节的依赖关系，顺序不是并列的。",
 3: "1 分钟：三个判断标准，每条规则都要过关。",
 4: "1 分半：把“机智”翻译成三条禁止——这是角色段最关键的设计。",
 5: "1 分半：边界四个决定，白名单宽、黑名单配替代。",
 6: "2 分钟：核心页，每条规则都对应一次实跑失败。",
 7: "1 分半：注入防御。攻击面列不完，所以归类。",
 8: "1 分半：三次取舍，删了多少字一目了然。",
 9: "1 分钟：两版对比，只作佐证不能排名。",
 10: "10 秒：收尾。",
}
for i, slide in enumerate(prs.slides, 1):
    if i in notes:
        slide.notes_slide.notes_text_frame.text = notes[i]
prs.save(sys.argv[1])
print("notes ok")
