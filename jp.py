#!/usr/bin/env python3
"""Last step of every run: writes the watch files in Japanese kanji.
Reads grid21.txt, grid21b.txt, corner8_cn.txt (Simplified Chinese, never changed here)
Writes pair21.txt, pair21b.txt (20 boxes each), big21.txt, big21b.txt (12 boxes each), corner8.txt. Usage: python3 jp.py"""
import os, re, sys, subprocess
from datetime import datetime
from zoneinfo import ZoneInfo
T=[1,3,2,34,4,5,6,16,7,17,11,12,13,14,15,24,9,19,28,38,21,23,22,25,26,36,8,18,10,20,32,35,33,31,30,40,27,37,29,39]
B=[1,2,3,32,4,5,11,12,13,15,25,21,24,23,31,22,33,34,14,30,6,16,7,17,8,18,10,20,9,19,28,29,26,27,36,40,35,39,37,38]
# 31 Dec 2026, 14:50 (his decision): 年轻风向 joins the news box, 时令 joins 新菜.
# 31 Dec 2026, 16:51 (his decision): bottom box 6 = 世界角落, a scene pair (lines 28 and 29 of grid21b.txt) that jp.py fills from scene_bank.txt.
# 31 Dec 2026, 16:12 (his decision): top box 8 = 食 beside 色. Left half: 新菜 (32), 健康真理 (31), 吃的诀窍 (35) and 养生饮品 (27) take turns, a drink every other time.
# Right half: 红灯夜话 (33). jp.py itself fills lines 27 and 33 from drink_bank.txt and redlight_bank.txt (auto_cells); the task only writes their names.
# 1 Jan 2027, 15:04 (his decision): top box 8 = food on the left, drinks on the right, no red-light cell; lines 23/24 show only true health rises.
# 1 Jan 2027 (his request): lines 23/24 are ONE pair from easy_train_bank.txt (随便练练|满身肌肉), in turn with 健康趋势 beside 健康数据 3.
# 1 Jan 2027, 15:13 (his decisions): bottom box 1 = walking (t7/t17, walk_bank.txt); box 10 = his good life (b26/b36); box 11 = two memories (b39/b40); all football in box 12. No recommendations.
# 12-box layout. ("t",n) = line n of grid21.txt, ("b",n) = line n of grid21b.txt.
# half = one cell or a list that takes turns; a box given as [ (left,right), ... ] takes turns as whole pairs.
t=lambda n:("t",n)
b=lambda n:("b",n)
# 1 Jan 2027, 15:22 (his decision): squares he emptied and will fill one by one; they show their own place until then
HOLD='下六左空 下六右空'.split()
x=lambda n:("x",n)
# 15:27 (his decision): real news takes the day|weather box for the run it has news; sky in bottom box 2; a second friend in bottom box 5
NEWS=[(t(3),t(4)),(t(1),t(2))]
# 1 Jan 2027, 16:16 (his decision): the upper rectangle is for today and health, the lower one for stories and pictures
# 1 Jan 2027, 16:51 (his decision): the upper rectangle is his day in order: today, food, can I train, half an hour, one minute, how it went,
# stretch and breath, sleep, a friend, good friends turn up, muscle grows, well body
MEAL=[(t(32),t(35)),(t(31),t(27))]   # the meal of this hour, else a truth about food beside a drink
# 1 Jan 2027, 19:50 (his decision): today, eating, breath, massage and points, strength, heart and lungs, one minute, stretch and balance,
# true account, sleep, friends (two kinds by turns), body vision
# 2 Jan 2027 (his decision, replaces the order above): today, eating, breath, points | heart and lungs, strength, stretch, neuromotor |
# one-minute moves, last 7 days, last 42 days, sleep
LONG=[(t(33),t(34)),(b(31),b(32))]   # the last 42 days; only when the run wrote no data there: a playful way to train (similar_bank.txt)
BIG_T=[NEWS,MEAL,(b(7),b(17)),(b(4),b(5)),
 (t(21),t(24)),(t(11),t(12)),(t(22),b(1)),(b(2),b(3)),
 (b(10),b(20)),(t(15),t(13)),LONG,(t(14),t(37))]
# lower: walking and sea, poem, a friend to contact | FM, seen | laughed at; stories at 5 6 9 10; luck at 7 8 11 12 (money, beauty, body, friends).
# The four luck boxes share one order per turn: even = his life, then luck arrives; odd = luck arrives, then he enjoys it.
BIG_B=[(t(7),t(17)),(t(28),t(38)),(b(11),[b(37),b(38),b(39),b(40)]),(b(9),b(19)),
 (t(26),t(36)),(t(10),t(20)),(b(26),b(36)),[(b(15),b(14)),(b(14),b(13))],
 (t(8),t(18)),(t(29),t(39)),(b(8),b(18)),(b(28),b(29))]
def turn():
    n=datetime.now(ZoneInfo("Australia/Sydney"))
    # 18 turns a day: 0-16 for the 05:00-21:00 runs, 17 for the midnight run (his request, 30 Dec 2026)
    return n.toordinal()*18+(17 if n.hour<5 else min(n.hour-5,16))
def big(boxes,k):
    out=[]
    for x in boxes:
        if isinstance(x,list): x=x[k%len(x)]
        out+= [h[k%len(h)] if isinstance(h,list) else h for h in x]
    return out
# a cell that had nothing to say shows its own name in the grid files; in the 12-box files it gives its place
# to a cell with content (another one of its own list, else one of SPARE that is not on the face)
NAMES={"x":["-"]*len(HOLD),"t":'今日要事 天气要点 今日新闻 新闻下句 世界何事 虚惊一场 落脚远方 魔改剧情 抬头看天 平行世界 健康数据 健康数据 健康数据 健康数据 健康趋势 虚惊下句 远方下句 剧情下句 看天下句 平行下句 常用锻炼 瑜伽拉伸 怎样练好 怎样开练 呼吸放松 八字小说 养生饮品 原创小诗 宠物名字 四字成语 健康真理 新菜推荐 红灯夜话 天气护身 吃的诀窍 小说下句 国粹之二 小诗下句 宠物台词 成语解释'.split(),"b":'打折消息 省钱秘籍 省时妙招 今日连载 连载弹幕 天使词典 奇怪念头 理想日子 此刻真言 道家鸡汤 联系何人 交友门路 情场招数 美人词句 风月之事 词典下句 念头下句 日子下句 真言下句 鸡汤下句 教授职场 智能治学 脑内工具 谈判技巧 工作提醒 书影推荐 诗歌推荐 世界角落 角落下句 年轻风向 智能技巧 交给机器 智能新闻 科技硬件 智能游戏 动漫推荐 足球怪位 足球战术 游戏新闻 放假记忆'.split()}
SPARE=[t(13),t(14),t(25),t(22),t(24),t(23),t(31),t(35),b(35)]
# an empty cell is filled from its own subject first, so that no box shows something foreign to its title
GROUPS=[[t(13),t(14),t(25),t(22),t(24),t(23),t(31),t(35)]+[t(11),t(12),t(15),t(21),t(32)],
 [b(26),b(27),b(36)],[b(35),b(39),b(40),b(37),b(38)]]
def near(c): return [q for g in GROUPS if c in g for q in g]+SPARE
def fill(boxes_list,k,G):
    empty=lambda c:G[c[0]][c[1]-1]==NAMES[c[0]][c[1]-1]
    faces=[]
    for boxes in boxes_list:
        out=[]
        for x in boxes:
            if x is NEWS or x is MEAL or x is LONG: x=x[0] if not any(empty(c) for c in x[0]) else x[1]
            if isinstance(x,list):
                # AI news and tech: shown as a pair only when both are real; one alone stands beside an AI tip; none: left out
                x=[(p if not (empty(p[0]) or empty(p[1])) else ((b(33) if not empty(b(33)) else b(34)),b(31))) if p==(b(33),b(34)) else p for p in x]
                o=[x[(k+i)%len(x)] for i in range(len(x))]
                x=next((p for p in o if not any(empty(c) for c in p)),o[0])
            for h in x:
                o=[h[(k+i)%len(h)] for i in range(len(h))] if isinstance(h,list) else [h]
                out.append(next((c for c in o if not empty(c)),o[0]))
        faces.append(out)
    used={c for f in faces for c in f}
    for f in faces:
        for i,c in enumerate(f):
            if empty(c):
                n=next((q for q in near(c) if q not in used and not empty(q)),None)
                if n: f[i]=n; used.add(n)
    return faces
# source character -> form to show, whatever the converter says
FIX={"抛":"抛",'钟':'鐘','炁':'気','撑':'撑','背':'背','绑':'縛',"吃":"吃","咽":"咽","须":"須","周":"周","僵":"僵","卜":"卜","娱":"娯","闲":"閑","朵":"朶","溉":"漑"}
def ok(c):
    try: c.encode("euc_jis_2004"); return True
    except UnicodeEncodeError: return False
def table():
    return dict(l.rstrip("\n").split("\t") for l in open("jp_map.tsv",encoding="utf-8") if "\t" in l)
def converter():
    try: import opencc
    except ImportError:
        subprocess.run([sys.executable,"-m","pip","install","-q","--break-system-packages","opencc-python-reimplemented"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    try:
        import opencc
        a,b=opencc.OpenCC("s2t"),opencc.OpenCC("t2jp")
        return lambda s:b.convert(a.convert(s))
    except Exception:
        m=table(); return lambda s:"".join(m.get(c,c) for c in s)
conv=converter()
# Words whose kanji depends on the word, not the character (needed when only the character table is available).
WORDS={"果干":"果乾","今里":"今里","斯托里区":"斯托里区","巴巴里岸":"巴巴里岸","旧里":"旧里","宝斗老里":"宝斗老里","千里":"千里","万里":"万里",'干尼亚':'干尼亜','布德瓦':'布徳瓦',"叮当":"叮当","皇后":"皇后","太后":"太后","王后":"王后","影后":"影后","天后":"天后","歌后":"歌后","视后":"視后","后羿":"后羿","后土":"后土","后妃":"后妃","后宫":"後宮",
"头发":"頭髪","长发":"長髪","短发":"短髪","白发":"白髪","理发":"理髪","洗发":"洗髪","卷发":"巻髪","假发":"仮髪","银发":"銀髪","剪发":"剪髪",
"复利":"複利","复杂":"複雑","重复":"重複","繁复":"繁複","复数":"複数","复制":"複製","复述":"複述","复议":"複議","干杯":"乾杯","干净":"乾浄","饼干":"餅乾","晒干":"晒乾","晾干":"晾乾","干燥":"乾燥"}
PLACES={l.split("|")[0] for l in open("redlight_bank.txt",encoding="utf-8") if l[0]!="#"}
def jp(s):
    r=conv(s)
    if len(r)!=len(s): m=table(); r="".join(m.get(c,c) for c in s)
    r=[FIX.get(a,b) for a,b in zip(s,r)]
    if s in PLACES: r=[a if a in "里斗干" else b for a,b in zip(s,r)]   # place names keep these characters
    for w,k in WORDS.items():
        i=s.find(w)
        while i>=0:
            r[i:i+len(w)]=list(k); i=s.find(w,i+1)
    return "".join(r)
# items that tell him nothing (his request, 30 Dec 2026): week number, "unchanged", empty weather phrases, bare formations
def low_value():
    bad=[]
    for f in ("grid21.txt","grid21b.txt"):
        for n,x in enumerate(open(f,encoding="utf-8").read().split(),1):
            if (f=="grid21.txt" and ((n==1 and re.search("第.+周|周数|年第",x)) or (n in (11,12,13,14,15) and "持平" in x)
                or (n==2 and x in ("一切都好","天气没事","放心出门","今夜安稳")))) or (f=="grid21b.txt" and n==38 and re.fullmatch("[一二三四五六]{3,4}阵?",x)):
                bad.append(f"{f} line {n}: {x}")
    return bad
# wu wei (his order, 1 Jan 2027): no cell may push him to try harder; a story, joke or health cell with such a word stops the run
PUSH="努力|拼命|加油|坚持|别漏|再努力|快一点|走快|快走加|加点|加练|加码|提速|待练|该练|久停|突破|冲刺|挑战|必胜|苦练|力竭|可增|可补|差一点|差点|再来|再快|再多|十个|十下|二十"
EFFORT="孟母三迁 愚公移山 铁杵磨针 夸父追日 精卫填海 囊萤夜读 凿壁偷光 悬梁刺股 卧薪尝胆 闻鸡起舞 八仙过海 后羿射日 龟兔赛跑 程门立雪 大禹治水 沉香劈山 嫦娥奔月 木兰从军 武松打虎 唐僧取经 马拉松赛 刘备三顾 毛遂自荐 女娲补天 盘古开天 诸葛借箭".split()
def pushy():
    bad=[]
    for f,ns in (("grid21.txt",(8,18,10,20,26,36,6,16,23,39)),("grid21b.txt",(5,6,16,8,18))):
        L=open(f,encoding="utf-8").read().split()
        bad+=[f"{f} line {n}: {L[n-1]}" for n in ns if (re.search(PUSH,L[n-1]) and not re.search("不|没|别太|免",L[n-1])) or L[n-1] in EFFORT]
    gone={l.split("|")[1] for l in open("chengyu_removed.txt",encoding="utf-8") if l.count("|")>1}
    L=open("grid21.txt",encoding="utf-8").read().split(); bad+=[f"grid21.txt line {n}: {L[n-1]} (removed idiom)" for n in (30,40) if L[n-1] in gone]
    gone=set(open("corner_removed.txt",encoding="utf-8").read().split()); bad+=[f"corner8_cn.txt: {x} (removed phrase)" for x in open("corner8_cn.txt",encoding="utf-8").read().split() if x in gone]
    gone={x.strip() for x in open("sports_never.txt",encoding="utf-8") if x[0]!="#"}
    L=open("grid21b.txt",encoding="utf-8").read().split(); bad+=[f"grid21b.txt line {n}: {L[n-1]} (sport)" for n in (26,36,39) if L[n-1] in gone]
    L=open("grid21.txt",encoding="utf-8").read().split(); bad+=[f"grid21.txt line {n}: {L[n-1]} (gain or loss)" for n in (23,) if re.search("还在|没丢|没走|照旧|依旧|如故|保住|照样|照长",L[n-1])]
    L=open("grid21.txt",encoding="utf-8").read().split(); bad+=[f"grid21.txt line {n}: {L[n-1]} (verdict or fall, say it another way)" for n in () if re.search("达标|走足|睡足|偏[低高轻长多少]|超|在掉|渐降|变差|变少|变短|下滑",L[n-1])]
    for f,ns in (("grid21.txt",(6,16,8,18,39)),("grid21b.txt",(5,6,16,8,18,10,20))):
        L=open(f,encoding="utf-8").read().split(); bad+=[f"{f} line {n}: {L[n-1]} (gain or loss)" for n in ns if re.search("没丢|依旧|照旧|照样|保住|还剩|抢到|更[快多好空强]|第一名",L[n-1])]
    return bad
def online():
    import urllib.request, json, fm_online
    try: return fm_online.four(json.load(urllib.request.urlopen(f"https://api.steampowered.com/ISteamUserStats/GetNumberOfCurrentPlayers/v1/?appid={fm_online.APP}",timeout=15))["response"]["player_count"])
    except Exception: return None
def auto_cells():
    # lines 27 and 33 of grid21.txt: the item shown longest ago; one per turn however often this script runs
    import random
    L=open("grid21.txt",encoding="utf-8").read().split()
    k=turn()
    for n,bank,log in ((27,"drink_bank.txt","drink_log.txt"),):
        rows=[l.rstrip("\n").split("|") for l in open(bank,encoding="utf-8") if l.strip() and l[0]!="#"]
        seen=[l.rstrip("\n").split("|") for l in open(log,encoding="utf-8")] if os.path.exists(log) else []
        on=True
        if seen and (seen[-1][1]==str(k) or not on): L[n-1]=seen[-1][2]; continue
        last={x[2]:i for i,x in enumerate(seen)}
        o=sorted((x[0] for x in rows),key=lambda x:last.get(x,-1))
        fresh=[x for x in o if x not in last]
        L[n-1]=random.choice(fresh or o[:max(1,len(o)//4)])
        if on: open(log,"a",encoding="utf-8").write(f"{datetime.now(ZoneInfo('Australia/Melbourne')):%Y-%m-%d %H:%M}|{k}|{L[n-1]}\n")
    open("grid21.txt","w",encoding="utf-8").write("\n".join(L)+"\n")
    # lines 28 and 29 of grid21b.txt: one scene pair from scene_bank.txt; every kind once before a kind returns, unused pairs first
    L=open("grid21b.txt",encoding="utf-8").read().split()
    rows=[l.rstrip("\n").split("|") for l in open("scene_bank.txt",encoding="utf-8") if l.strip() and l[0]!="#"]
    seen=[l.rstrip("\n").split("|") for l in open("scene_log.txt",encoding="utf-8")] if os.path.exists("scene_log.txt") else []
    SCENES=False   # off the face since 1 Jan 2027, 15:22
    if not SCENES: L[27],L[28]="世界角落","角落下句"
    elif seen and seen[-1][1]==str(k): L[27],L[28]=seen[-1][2:4]
    else:
        last={x[2]:i for i,x in enumerate(seen)}; kinds=sorted({x[2] for x in rows})
        lk={x[4]:i for i,x in enumerate(seen)}
        n={q:sum(x[4]==q for x in seen) for q in kinds}   # least used kinds only, the longest unseen half of them
        low=sorted((q for q in kinds if n[q]==min(n.values())),key=lambda q:lk.get(q,-1))
        kind=random.choice(low[:(len(low)+1)//2])
        ps=sorted((x for x in rows if x[2]==kind),key=lambda x:last.get(x[0],-1))
        x=random.choice([p for p in ps if p[0] not in last] or ps[:2])
        L[27],L[28]=x[0],x[1]
        open("scene_log.txt","a",encoding="utf-8").write(f"{datetime.now(ZoneInfo('Australia/Melbourne')):%Y-%m-%d %H:%M}|{k}|{x[0]}|{x[1]}|{kind}\n")
    # lines 26|36: a pair of money_life_bank.txt; lines 39 and 40: two memories of different kinds; line 37 on every other turn: the FM inbox
    def pick(bank,tag,log,rows=None):
        rows=rows or [l.strip() for l in open(bank,encoding="utf-8") if l.strip() and l[0]!="#"]
        seen=[l.rstrip("\n").split("|",3) for l in open(log,encoding="utf-8")] if os.path.exists(log) else []
        now=[x for x in seen if x[1]==str(k) and x[2]==tag]
        if now: return now[-1][3]
        last={x[3]:i for i,x in enumerate(seen)}
        now=set(open("grid21.txt",encoding="utf-8").read().split())|set(L)   # never what another box says in this run
        rows=[r for r in rows if not now&set(r.split("|"))] or rows
        x=random.choice([r for r in rows if r not in last] or sorted(rows,key=lambda r:last.get(r,-1))[:max(1,len(rows)//4)])
        open(log,"a",encoding="utf-8").write(f"{datetime.now(ZoneInfo('Australia/Melbourne')):%Y-%m-%d %H:%M}|{k}|{tag}|{x}\n")
        return x
    odd=k%2==1   # the order of the four luck boxes
    L[25],L[35]=pick(*(("luck_money_bank.txt","财来了") if odd else ("money_life_bank.txt","钱生钱")),"auto_log.txt").split("|")
    L[12]=pick("approach_bank.txt","搭讪","auto_log.txt")   # right half of bottom box 8 on odd turns
    L[1],L[2]=pick("neuro_bank.txt","身法","auto_log.txt").split("|")   # top box 8
    L[9]=pick("minute_bank.txt","一分左","auto_log.txt"); L[19]=pick("minute_bank.txt","一分右","auto_log.txt")
    two=lambda f,w=None:["|".join(l.strip().split("|")[:2]) for l in open(f,encoding="utf-8") if l.strip() and l[0]!="#" and (w is None or l.strip().split("|")[2] in w)]
    L[3],L[4]=pick("massage_bank.txt","按摩","auto_log.txt",two("massage_bank.txt")).split("|")   # top box 4
    L[30],L[31]=pick("similar_bank.txt","玩着练","auto_log.txt",["|".join(l.strip().split("|")[1:3]) for l in open("similar_bank.txt",encoding="utf-8") if l.strip() and l[0]!="#"]).split("|")   # stand-in for top box 11
    h=datetime.now(ZoneInfo("Australia/Melbourne")).hour
    L[0]=pick("stretch_day_bank.txt" if 5<=h<19 else "bed_stretch_bank.txt","拉伸" if 5<=h<19 else "床上","auto_log.txt")   # right half of top box 7
    L[7],L[17]=pick(*(("luck_body_bank.txt","身强了") if odd else ("body_vision_bank.txt","肌肉")),"auto_log.txt").split("|")
    L[27],L[28]=pick(*(("luck_friend_bank.txt","友来了") if odd else ("friend_life_bank.txt","好朋友")),"auto_log.txt").split("|")   # bottom box 6 since 1 Jan 2027, 15:34
    L[11]=pick("chat_spot_bank.txt","闲聊","auto_log.txt")   # right half of top box 9
    L[14]=pick("encounter_bank.txt","相遇","auto_log.txt")   # his life on the left, the beauty of line 14 on the right
    # top box 3: method | what it is good for; the one that suits this run's training first, unless shown in the last runs; otherwise by the hour
    kind=("早练" if h<9 else "练静" if h<12 else "饭静" if h<14 else "练静" if h<18 else "饭静" if h<20 else "睡") if h>=5 else "睡"
    g=open("grid21.txt",encoding="utf-8").read().split(); move="".join(g[q-1] for q in (11,12,21,24)); R=two("breath_bank.txt",kind)
    if "练" in kind:
        late=[l.rstrip("\n").split("|",3)[3] for l in open("auto_log.txt",encoding="utf-8") if "|呼吸|" in l][-12:]
        fit=[r for w,m in (("坡","缩唇慢呼"),("绳","鼻吸嘴呼"),("床","落地呼气"),("蹲","起身呼气"),("俯卧撑","推起呼气"),("平板","浅呼不憋"),("死虫","伸腿呼气")) if w in move for r in R if r.startswith(m) and r not in late]
        R=fit[:1] or R
    L[6],L[16]=pick("breath_bank.txt","呼吸","auto_log.txt",R).split("|")
    # FM shares one square since 2 Jan 2027: odd position (37), tactic (38), inbox (39), players online (40) by turns, right of the friend; the absurd pairs are off the face
    if odd: pick("idiom_pair_bank.txt","角成语","auto_log.txt")
    L[38]=pick("fm_inbox_bank.txt","收件箱","auto_log.txt"); L[39]=online() or "放假记忆"   # players of FM27 right now
    kind=("爸爸笑话 冷眼 反向鸡汤 娃 街头 爸爸笑话 翻译 怪念头 反向鸡汤 冷眼 墨菲 娃 黑色幽默".split())[k%13]   # the kinds of jokes by turns
    L[8],L[18]=pick("see_laugh_bank.txt","看见笑话","auto_log.txt",two("see_laugh_bank.txt",kind)).split("|")   # bottom box 4
    open("grid21b.txt","w",encoding="utf-8").write("\n".join(L)+"\n")
def main():
    auto_cells()
    bad=low_value()+pushy()
    if bad: sys.exit("LOW VALUE, rewrite and run again: "+"; ".join(bad))
    lost=[]
    def write(dst,lines):
        out=[jp(x) for x in lines]
        assert all(len(x)==4 for x in out)
        for x,y in zip(lines,out):
            lost.extend((x,c) for c in y if not ok(c))
            if x!=y: print(x,"->",y)
        open(dst,"w",encoding="utf-8").write("\n".join(out)+"\n")
    for src,dst,o in (("grid21.txt","pair21.txt",T),("grid21b.txt","pair21b.txt",B)):
        L=open(src,encoding="utf-8").read().split()
        assert len(L)==40 and sorted(o)==list(range(1,41))
        write(dst,[L[i-1] for i in o])
    G={"t":open("grid21.txt",encoding="utf-8").read().split(),"b":open("grid21b.txt",encoding="utf-8").read().split(),"x":HOLD}
    for dst,c in zip(("big21.txt","big21b.txt"),fill((BIG_T,BIG_B),turn(),G)):
        assert len(c)==24
        write(dst,[G[f][n-1] for f,n in c])
    L=open("corner8_cn.txt",encoding="utf-8").read().split(); assert len(L)==2
    # his decision, 2 Jan 2027: on odd turns the corner shows two fine idioms instead of the couplet or spell
    if turn()%2:
        q=[l.rstrip("\n").split("|",3) for l in open("auto_log.txt",encoding="utf-8") if "|角成语|" in l]
        L=next((x[3] for x in reversed(q) if x[1]==str(turn())),"|".join(L)).split("|")
    write("corner8.txt",L)
    print("NOT IN JAPANESE FONT:",lost or "none")
if __name__=="__main__": main()
