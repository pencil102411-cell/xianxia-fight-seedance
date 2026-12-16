#!/usr/bin/env python3
"""检查一条仙侠打斗/御剑/特效 Seedance 2.5 提示词（v2 融合版）。

用法：py -3 check_prompt.py <提示词文本文件> [--flight] [--single-shot] [--music] [--not-canvas]
  --flight       纯御剑飞行/破云/巨兽奇观长镜（ASL 3-5s，不误报切镜少，允许远去成点）
  --single-shot  首帧单镜头（一镜到底），改查有没有误写切镜/推摇
  --music        用户明确要配乐时加，不查音乐禁词
  --not-canvas   不上画布、或画布 MCP 支持参考音频时加，允许 (音频N)

退出码：0 没有「必须改」；1 有「必须改」；2 读不到文件。
"""
import argparse
import re
import sys

HEADERS = ["素材引用", "生成目标", "光影设计", "时间轴", "保持一致"]
MUSIC_WORDS = ["音乐", "背景音乐", "BGM", "配乐", "器乐", "旋律", "氛围铺底音"]
VAGUE = ["炫酷", "华丽", "强大灵力", "强大的灵力", "仙气爆发", "满屏能量", "神秘光芒", "霸气", "震撼", "充满力量", "凌厉"]
CG_WORDS = ["虚幻引擎", "UE5", "Unreal", "Niagara", "Emissive", "Afterglow", "粒子系统",
            "CG质感", "CG 质感", "8K", "渲染", "采样"]
TASK_WORDS = ["修改", "替换", "增加", "删除", "延长", "延续", "续写"]
MEDIUM = "雾|尘|烟|落叶|红叶|叶|水|雪|云|碎|草|石|沙|地面|瓦|火星|余烬|雨"
LIT = "照亮|打亮|映|染|受光|反光|勾亮|点亮|倒映"
AFTERMATH = "飘落|慢飘|缓|余烬|尘|烟|俯拍|大远景|压黑|留下|收拢|远去|缩成|小点|反应|定姿"
STRONG_CAMERA = (
    "穿越机|FPV|环绕|急推|急拉|crash|手持|跟拍|甩镜|whip|追尾|平行侧跟|侧跟|"
    "虚焦拉推|变速拉推|Speed Ramp|正俯拍|俯冲跟|跟着.{0,4}(翻滚|飞|下坠)"
)
SHOT_SIZES = re.compile(r"大远景|(?<!大)远景|全景|中景|近景|特写")
NEG = re.compile(r"没有|没|不|无|别|免得|非")
EYES_OK = re.compile(r"(眼睛|人眼|瞳孔|鸟眼)[^。]{0,20}不发光|不发光[^。]{0,6}(眼|人眼)")
EYE_REFLECT_OK = re.compile(r"(瞳孔|虹膜|眼)[^，。；]{0,12}(映出|倒映|反光|反射)")
PUNCT = re.compile(r"[\s，。、；：！？“”‘’（）()《》【】〈〉…—·,.;:!?\-\[\]{}<>\"']")


def split_blocks(text):
    marks = [(m.group(1), m.start(), m.end()) for m in re.finditer(r"【([^】]*)】", text)]
    blocks = {}
    for i, (name, _, end) in enumerate(marks):
        stop = marks[i + 1][1] if i + 1 < len(marks) else len(text)
        blocks.setdefault(name, text[end:stop])
    return marks, blocks


def clauses(text):
    return [c.strip() for c in re.split(r"[，。；！？\n]", text) if c.strip()]


def hits_without_negation(text, pattern):
    return [c for c in clauses(text) if re.search(pattern, c) and not NEG.search(c)]


def short(items, n=2):
    return "。原文：" + "".join(f"「{x[:32]}」" for x in items[:n]) + ("……" if len(items) > n else "")


def check_lessons(blocks, segments, prev, single_shot, flight):
    """v2 实测经验与冲突裁决校验（全部为「建议看」）。"""
    warn = []
    body = "\n".join(blocks.get(k, "") for k in ("生成目标", "光影设计", "时间轴"))
    timeline = blocks.get("时间轴", "")

    # 1. 严禁自下往上打脸；允许侧面受光与瞳孔真实物理反光，但同段须锁正常人眼
    if re.search(r"从下往上[^。，]{0,6}照", body):
        warn.append("写了光「从下往上照」：实测最易诱发发光眼；改为侧面或斜前方受光，并锁死正常人眼")
    face_lit = (
        r"(照亮|打亮|映|染|照着|照在|勾亮)[^，。；]{0,8}(脸|面颊|鼻梁)"
        r"|(脸|面颊)[^，。；]{0,4}(被|映成|染成|照得)[^，。；]{0,10}(光|红|蓝|绿|金|紫|橙)"
    )
    for a, b, line in segments:
        if re.search(face_lit, line) and not EYES_OK.search(line) and not EYE_REFLECT_OK.search(line):
            warn.append(f"{a}-{b}s 法术光照到了脸，建议同一段补一句「眼睛为正常深棕色人眼、本身不发光」（v2 允许侧面强光贴脸受光，但须锁人眼）")

    # 2. 冰霜不写上脸
    hits = hits_without_negation(
        body,
        r"(霜|冰|雪)[^，。；]{0,10}(脸|眉|睫毛|眼皮|眼角)|(脸|眉|睫毛|眼皮|眼角)[^，。；]{0,6}(霜|冰)"
        r"|(擦着|碰到|擦过|贴着)[^，。；]{0,6}(脸|眉|眼)",
    )
    if hits:
        warn.append("冰霜写到了脸上或擦着脸：实测霜会糊脸；冰只写在身外一臂远并写「脸上始终没有霜」" + short(hits))

    # 3. 禁止群阵「拉长成」
    hits = hits_without_negation(body, r"拉长成|越拉越长")
    if hits:
        warn.append("「拉长成」会被照字面执行导致尾巴钉死边缘；群阵写「整体移动，长短形状不变」" + short(hits))

    # 4. 禁止踩坑小动作
    if re.search(r"响指|弹指", body):
        warn.append("打响指/弹指太装且看不出射出；改成单手掐诀或翻手弹出")
    if re.search(r"双指夹", body):
        warn.append("双指夹刃易画成单指点刃，建议换格挡或闪避身法")

    # 5. 表情克制防歪嘴笑
    hits = [
        c for c in hits_without_negation(body, r"笑|嘴角[^，。；]{0,3}(上扬|上翘|勾)|挑眉|轻蔑")
        if not re.search(r"眼神|目光", c) or "笑" in c
    ]
    if hits:
        warn.append("写了笑/挑眉/轻蔑易出歪嘴笑；轻蔑放眼神里，写「神情平静，嘴唇闭着，嘴角平直」" + short(hits))

    # 6. 防黑屏审核脱敏
    hits = hits_without_negation(body, r"溢血|鲜血|血珠|血雾|(身上|衣服|衣袍|袍子|纱袍|皮肤|肩上)[^，。；]{0,6}(着火|在烧|烧起来|火苗)")
    if hits:
        warn.append("写了鲜血/溢血或人身上着火：实测可能触发黑屏拦截；脱敏写成「细细红痕」「嘴角一丝暗红」「衣摆燎焦冒火星、火在身外人未着火」" + short(hits))

    # 7. 出招飞行不能慢悠悠（慢动红叶/悬念/飘落不受影响）
    hits = [
        c for c in clauses(timeline)
        if re.search(r"慢慢|缓缓|缓慢|慢悠悠", c)
        and re.search(r"(飞|射|冲|砸|扑|撞)向|推出|出掌|甩出|射出|冲过|飞过去|出手", c)
    ]
    if hits:
        warn.append("出招或飞行写了「慢慢/缓缓」：生成默认偏慢，动作与飞行请写「不到半秒/瞬间」" + short(hits))

    # 8. 放出去的冰不发光
    hits = [
        c for c in hits_without_negation(
            body, r"冰(刃|锥|块|刺|晶|柱|棱)[^，。；]{0,8}(发光|灵光|透光)|冰(里|内部|中)[^，。；]{0,6}光"
        )
        if not re.search(r"霜点|光雾", c)
    ]
    if hits:
        warn.append("放出去的实冰写成了发光（像贴图）；写实真冰不发光（薄透厚蓝、气泡白霜）" + short(hits))

    # 9. v2 冲突裁决 C7：仅警告“灵力写成丝带/水带”，放行实体飘带/寒银铁线/绳镖
    hits = [c for c in clauses(body) if re.search(r"(灵力|灵气|法力)[^，。；]{0,10}(丝带|水带)|水带", c)]
    if hits:
        warn.append("无形灵力写成了丝带/水带，实测易糊成发光塑料带；灵力改写光雾裹微粒（实体真丝飘带/寒银钢丝不受限）" + short(hits))

    # 10. v2 冲突裁决 C8：高空俯冲允许1-2镜负手，仅警告近身/全程负手
    if re.search(r"(一直|始终|全程)[^，。；]{0,6}负在?(背后|身后|后)", body):
        warn.append("写死「全程/一直负手」易导致近身站桩；v2 仅建议在高空俯冲/悬停的 1-2 镜用双手负后")

    # 11. 特效图防带脏背景
    for line in blocks.get("素材引用", "").splitlines():
        if re.search(r"\(图片\d+\)", line) and "归" in line and "所有" in line and "不取" not in line:
            warn.append(f"特效/道具图没写「不取图片背景」：实测参考图底色会带进视频。{line.strip()[:30]}……")

    # 12. v2 冲突裁决 C1：单人御剑/远去成点/巨兽奇观不强制要求大远景写双人左右
    solo_scale_kw = re.compile(r"远去|缩成|小点|红点|黑点|巨龙|巨兽|云洞|云锥|尾迹|朝阳|庭院|山城")
    for a, b, line in segments:
        places = set(re.findall(r"画面(?:左|右|上|下|正中|中间|中)|左侧|右侧|左上|左下|右上|右下", line))
        if not flight and "大远景" in line and len(places) < 2 and not solo_scale_kw.search(line):
            warn.append(f"{a}-{b}s 双人大远景未写清双方在画面哪一侧（若是单人御剑/远去成点/巨物奇观请加 --flight 或写明尾迹锚点）")
        sizes = {m.group(0) for m in SHOT_SIZES.finditer(line)}
        if len(sizes) > 1 and not re.search(r"切|刀|推|拉|环绕|穿越机|甩|摇|虚焦|变速", line):
            warn.append(f"{a}-{b}s 一段写了多个景别（{'、'.join(sorted(sizes))}）却无切镜/拉推词，模型常只拍出一个")

    if single_shot:
        if len(segments) > 1:
            warn.append("首帧单镜头的【时间轴】只写一段，写多段模型会切镜")
        hits = hits_without_negation(timeline, r"切到|快切|推近|摇镜|镜头往.{0,4}摇")
        if hits:
            warn.append("首帧单镜头写了切镜、推近或摇镜：实测模型会自行换景别" + short(hits))
        if not re.search(r"一镜到底|只有一个镜头", blocks.get("生成目标", "")):
            warn.append("首帧单镜头的【生成目标】要写死「只有一个镜头，一镜到底，固定机位，不切镜头，不换景别」")
    elif prev >= 8 and timeline and not re.search(STRONG_CAMERA, timeline):
        warn.append("未检测到强运镜（穿越机/环绕/急推急拉/虚焦拉推/追尾俯拍/平行侧跟/手持跟拍），平拍易显得太平")

    return warn


def check(text, music=False, canvas=True, single_shot=False, flight=False):
    must, warn = [], []
    marks, blocks = split_blocks(text)

    names = [m[0] for m in marks]
    missing = [h for h in HEADERS if h not in names]
    if missing:
        must.append("缺少区块：" + "、".join(missing))
    known = [n for n in names if n in HEADERS]
    if known != [h for h in HEADERS if h in known]:
        must.append("五个区块顺序不对，应为：" + " → ".join(HEADERS))
    extra = sorted({n for n in names if n not in HEADERS})
    if extra:
        must.append("【】只能做五区块标题（在 Seedance 中代表字幕），这些要改掉：" + "、".join(extra))

    for m in re.finditer(r"\(([^()]*)\)", text):
        if not re.fullmatch(r"(图片|视频|音频)[1-9]\d*", m.group(1)):
            must.append(f"半角括号在 Seedance 中表示音乐，术语括注请改全角：{m.group(0)}")
    for m in re.finditer(r"（\s*(图片|视频|音频)\s*\d+\s*）|@(图片|视频|音频)\d+", text):
        must.append(f"素材引用必须写成半角 (图片N)：{m.group(0)}")
    for m in re.finditer(r"(?<![(（@])(图片|视频|音频)\s*\d+", text):
        must.append(f"素材引用漏括号：{m.group(0)}")
    if canvas and re.search(r"\(音频\d+\)", text):
        must.append("默认按画布不支持参考音频检查，请改文字描述（不上画布、或画布 MCP 支持参考音频时加 --not-canvas）")
    for kind in ("图片", "视频", "音频"):
        nums = sorted({int(n) for n in re.findall(rf"\({kind}(\d+)\)", text)})
        if nums and nums != list(range(1, nums[-1] + 1)):
            must.append(f"{kind}编号不连续：{nums}")
    placeholders = sorted(set(re.findall(r"@[^\s，。、；：(（]{1,12}", text)))
    if placeholders:
        warn.append("含占位符，上画布前需替换为 (图片N)：" + "、".join(placeholders))

    timeline = blocks.get("时间轴", "")
    segments = []
    for line in timeline.splitlines():
        m = re.match(r"\s*(\d+(?:\.\d+)?)\s*[-–—]\s*(\d+(?:\.\d+)?)\s*[sS秒]?\s*[：:]", line)
        if m:
            segments.append((m.group(1), m.group(2), line))
    if timeline and not segments:
        must.append("【时间轴】未找到时间段，格式应为「0-2s：……」")
    prev = 0
    for a, b, _ in segments:
        if "." in a or "." in b:
            must.append(f"时间戳只能用整数秒：{a}-{b}s")
            continue
        if int(a) != prev:
            must.append(f"时间段未首尾相接：上段止于 {prev}s，本段起于 {a}s")
        prev = int(b)
    if segments and not 4 <= prev <= 30:
        must.append(f"总时长 {prev}s，单条需在 4–30s 之间，超长请拆条")

    length = len(PUNCT.sub("", timeline))
    limit = 4000 if prev <= 15 else 6000
    if length > limit:
        must.append(f"【时间轴】{length} 字，超 {limit} 字上限")

    if not music:
        for name in ("生成目标", "保持一致"):
            lost = [w for w in MUSIC_WORDS if w not in blocks.get(name, "")]
            if name in blocks and lost:
                must.append(f"【{name}】音乐禁词不全，缺：" + "、".join(lost))

    keep = blocks.get("保持一致", "")
    if keep and "不发光" not in keep:
        warn.append("【保持一致】缺少「不发光」人眼约束（除非剧情特殊血瞳设定）")
    if len([x for x in keep.splitlines() if x.strip()]) > 5:
        warn.append("【保持一致】超过 5 行，建议精简")

    for m in re.finditer(r"\d+\s*(?:帧|fps|FPS)|\d+\s*倍(?:速|升格)?", text):
        warn.append(f"帧率/倍率不要写进提示词，改写为看得见的物理画面：{m.group(0)}")
    hits = [w for w in VAGUE if w in text]
    if hits:
        warn.append("空话形容词，请换成看得见的画面：" + "、".join(hits))
    hits = [w for w in CG_WORDS if w.lower() in text.lower()]
    if hits:
        warn.append("游戏引擎/渲染术语易把画面拉向 CG：" + "、".join(hits))
    hits = [w for w in TASK_WORDS if w in text]
    if hits:
        warn.append("出现了易被误判为编辑/延长的词（参考生视频请改用「保持/承接」）：" + "、".join(hits))
    for m in re.finditer(r"(?<!画面)(?<!自己的)(?<!他的)(?<!她的)[左右][手脚肩臂侧边]", timeline):
        warn.append(f"方位请写明「画面左/右」或「她自己的左手」：{m.group(0)}")
        break

    for a, b, line in segments:
        if "同镜" not in line and "mm" not in line:
            warn.append(f"{a}-{b}s 建议写精确焦距（同镜连续写「同镜连续」）")
        if "结束时" not in line and "结束" not in line:
            warn.append(f"{a}-{b}s 缺少「结束时：」状态锚点")

    if timeline:
        if not re.search(LIT, timeline):
            warn.append("时间轴未写受光（特效照亮了谁/什么介质？）")
        if not re.search(MEDIUM, timeline):
            warn.append("时间轴未写环境介质（红叶、飞雪、水洼、雾、尘、云海……）")
        tail = "".join(s[2] for s in segments[-2:]) if segments else ""
        if tail and not re.search(AFTERMATH, tail):
            warn.append("结尾缺少余波、定姿、远去成点或双反应收尾")
        if not single_shot and prev >= 8 and not re.search("俯拍|俯瞰|大远景|远景|全景", timeline):
            warn.append("缺少交代全局空间的大远景/俯拍/全景")
        # v2 冲突裁决 C6：纯御剑/巨兽飞行模式(--flight)允许 ASL 3-5s 长镜，不按密集缠斗报切镜偏少
        if not single_shot and not flight and len(re.findall("mm", timeline)) < max(2, prev // 5):
            warn.append(f"{prev} 秒打斗切镜偏少（若是御剑长镜/巨兽奇观请加 --flight）")

    warn += check_lessons(blocks, segments, prev, single_shot, flight)
    return must, warn


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="检查仙侠打斗/御剑/特效 Seedance 2.5 提示词（v2）")
    ap.add_argument("file")
    ap.add_argument("--flight", action="store_true", help="御剑飞行/破云/巨兽长镜模式")
    ap.add_argument("--single-shot", action="store_true", help="首帧单镜头一镜到底模式")
    ap.add_argument("--music", action="store_true", help="允许配乐，不查音乐禁词")
    ap.add_argument("--not-canvas", action="store_true", help="不上画布、或画布 MCP 支持参考音频时加，允许 (音频N)")
    args = ap.parse_args()
    try:
        with open(args.file, encoding="utf-8-sig") as f:
            text = f.read()
    except OSError as e:
        print(f"读不到文件：{e}")
        return 2
    must, warn = check(text, music=args.music, canvas=not args.not_canvas, single_shot=args.single_shot, flight=args.flight)
    print(f"必须改：{len(must)} 条")
    for x in must:
        print("  ✗ " + x)
    print(f"建议看：{len(warn)} 条")
    for x in warn:
        print("  ? " + x)
    if not must and not warn:
        print("通过：格式、v2 实测底线与避坑项全部无误。")
    return 1 if must else 0


if __name__ == "__main__":
    sys.exit(main())
