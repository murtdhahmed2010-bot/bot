import os
import random
import json
import uuid
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, InlineQueryResultArticle, InputTextMessageContent, InputFile
from telegram.error import TelegramError
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, InlineQueryHandler, ContextTypes

BOT_TOKEN = os.environ.get("BOT_TOKEN", "9175542474:AAFA7r5TJrSWpT7jbBF_N7xXGsY70JY2QIc")
BOT_USERNAME = "Hgowh_bot"

def load_json(f, d):
    if os.path.exists(f):
        try:
            with open(f, "r", encoding="utf-8") as x: return json.load(x)
        except: return d
    return d

def save_json(f, d):
    try:
        with open(f, "w", encoding="utf-8") as x: json.dump(d, x, ensure_ascii=False, indent=4)
    except: pass

def load_users(): return set(load_json("users.json", []))
def save_users(u): save_json("users.json", list(u))
def load_banned(): return set(load_json("banned.json", []))
def save_banned(b): save_json("banned.json", list(b))
def load_channels(): return load_json("channels.json", [])
def load_custom(): return load_json("custom.json", {})

DEFAULT_PHRASES = {
    "kiss": {"low": ["لو رافض مو افضل؟ 🙄", "بوستك ماطفت ناري 👍"], "mid": ["مو بوسه عسل 🌝", "قبلةٌ منك تُضيءُ عتمتي 🌚"], "high": ["اشبعك بوس اذا رايدني ابوس", "خدي صار احمر من قوه البوسه"]},
    "hug": {"low": ["لو رافض مو احسن؟ 🙄", "هذا جلاق مو حضن 😠"], "mid": ["هالحضن لو ويا بوسه لكان احلى", "حضنك ادفى من بطانيتي"], "high": ["حضنك وطن 💘", "حضن المحبوب هو الملجأ"]},
    "love": {"low": ["ياخاين الك يوم 👍"], "mid": ["ادري بيك تحبني ماداعي الكلام 😌"], "high": ["حبيتك شجاني وماحسبت حساب", "احبك من الابهر"]},
    "friendship": {"low": ["صداقتكم تحتاج وقفة جادة 👍"], "mid": ["صداقة حلوة ومستمرة 🤝"], "high": ["أعز اصدقاء بالدنية 🔥"]},
    "crush": {"low": ["ابد ممهتم بيك 🙄"], "mid": ["كو شوية إعجاب خفيف 🌚"], "high": ["ميت عليك وكع بيك الحب 🔥"]},
    "missing": {"low": ["ولا عبالك موجود 🙄"], "mid": ["يذكرك بين فترة وفترة ☹️"], "high": ["طكات الشوق ماكلة كلبه 🔥"]}
}

def get_phrases(): return load_json("builtin.json", DEFAULT_PHRASES)
def save_phrases(p): save_json("builtin.json", p)

def get_target_list(cat, lvl):
    b = get_phrases()
    if cat in b: return b[cat].get(lvl, [])
    c = load_custom()
    if cat in c: return c[cat].get(lvl, [])
    return []

def pick_message(cat, power):
    lvl = "low" if power <= 49 else ("mid" if power <= 80 else "high")
    lst = get_target_list(cat, lvl)
    return random.choice(lst) if lst else "لا توجد عبارات."

def _esc(t): return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
def _clickable(n, i): return f'<a href="tg://user?id={i}">{_esc(n)}</a>'

async def is_subscribed(bot, uid):
    chs = load_channels()
    if not chs: return True
    for ch in chs:
        try:
            m = await bot.get_chat_member(chat_id=ch.get("username"), user_id=uid)
            if m.status not in ["creator", "administrator", "member"]: return False
        except: return False
    return True

def fsub_kb():
    chs = load_channels()
    kb = [[InlineKeyboardButton(f"📢 {c.get('title','قناة')}", url=c.get("link","https://t.me/"))] for c in chs]
    kb.append([InlineKeyboardButton("✅ تحقق", callback_data="check_fsub")])
    return InlineKeyboardMarkup(kb)

def main_menu_kb():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("💋 قسم القياسات", callback_data="menu_measurements")],
        [InlineKeyboardButton("🎮 قسم الالعاب التنافسيه", callback_data="menu_games")],
        [InlineKeyboardButton("📨 قسم الهمسه", callback_data="menu_whisper")],
        [InlineKeyboardButton("🎵 قسم بحث اليوتيوب", callback_data="menu_youtube")],
    ])

def measurements_kb():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("💋 قياس قوة بوستك", callback_data="self_test_kiss")],
        [InlineKeyboardButton("🫂 قياس قوة حضنتك", callback_data="self_test_hug")],
        [InlineKeyboardButton("❤️ قياس نسبة الحب", callback_data="self_test_love")],
        [InlineKeyboardButton("💘 نسبة الصداقة", callback_data="self_test_friendship")],
        [InlineKeyboardButton("🌚 نسبة الاعجاب", callback_data="self_test_crush")],
        [InlineKeyboardButton("☹️ نسبة الاشتياق", callback_data="self_test_missing")],
        [InlineKeyboardButton("🔙 رجوع", callback_data="back_to_main")]
    ])

def games_kb():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("❌⭕️ لعبة إكس أو", switch_inline_query_current_chat="xo_")],
        [InlineKeyboardButton("💍 روليت الزواج", switch_inline_query_current_chat="roulette_10")],
        [InlineKeyboardButton("🔙 رجوع", callback_data="back_to_main")]
    ])

def whisper_kb():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("✍️ إنشاء همسة", switch_inline_query_current_chat="همسة ")],
        [InlineKeyboardButton("🔙 رجوع", callback_data="back_to_main")]
    ])

def youtube_kb():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🎵 ابحث عن أغنية", switch_inline_query_current_chat="يوت ")],
        [InlineKeyboardButton("🔙 رجوع", callback_data="back_to_main")]
    ])

def get_xo_kb(board, rid):
    kb = []
    for r in range(3):
        row = []
        for c in range(3):
            i = r*3 + c
            v = board[i] if i < len(board) else ""
            row.append(InlineKeyboardButton(v if v else "⬜", callback_data=f"xo_move_{rid}_{i}"))
        kb.append(row)
    return InlineKeyboardMarkup(kb)

async def handle_inline(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    u = update.inline_query.from_user
    if u.id in load_banned(): return
    q = update.inline_query.query.strip()
    sid = str(u.id)
    name = u.full_name
    context.bot_data[sid] = {"name": name, "username": u.username}
    link = _clickable(name, u.id)
    res = []

    if q.startswith("xo_"):
        rid = str(uuid.uuid4())[:8]
        res = [InlineQueryResultArticle(id="xo", title="❌⭕️ إكس أو", description="اضغط للعب", input_message_content=InputTextMessageContent(f"اضغط الزر للعب XO مع {name} ❌⭕️", parse_mode="HTML"), reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("✅ موافق", callback_data=f"xo_join_{rid}_{sid}")]]))]
    elif q.startswith("roulette_"):
        parts = q.split("_")
        mc = int(parts[1]) if len(parts)>1 and parts[1].isdigit() else 10
        rid = str(uuid.uuid4())[:8]
        txt = f"روليت الزواج 💍 | @{BOT_USERNAME}\n\nعدد المُشاركين 0/{mc}\n\nلم يتم تدوير العجلة لحد الان 🧑‍❤️‍🧑"
        res = [InlineQueryResultArticle(id="roulette", title=f"💍 روليت ({mc})", description="اضغط للبدء", input_message_content=InputTextMessageContent(txt), reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🎯 مشاركة", callback_data=f"roulette_join_{rid}_{mc}")],[InlineKeyboardButton("🎡 تدوير", callback_data=f"roulette_spin_{rid}_{sid}_{mc}")]]))]
    elif q.startswith("يوت "):
        song = q.replace("يوت ", "").strip()
        if song:
            url = f"https://www.youtube.com/results?search_query={song.replace(' ', '+')}"
            res = [InlineQueryResultArticle(id="yt", title=f"🎵 {song}", description="اضغط للفتح", input_message_content=InputTextMessageContent(f"🎼 **النتيجة:** {song}\n\n🔗 [مشاهدة]({url})", parse_mode="Markdown"))]
    elif q and not q.startswith("xo") and not q.startswith("roulette"):
        parts = q.split()
        tgt = None
        if len(parts) > 1 and parts[-1].startswith("@") and len(parts[-1])>1:
            tgt = parts[-1]
            txt = " ".join(parts[:-1])
        else:
            txt = q
        if tgt:
            res = [InlineQueryResultArticle(id="wh_u", title=f"همسة لـ {tgt}", description="اضغط", input_message_content=InputTextMessageContent(f"🔒 همسة سرية الى {tgt}", parse_mode="HTML"), reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔓 قراءة", callback_data=f"wh_open_{txt}")]]))]
        else:
            res = [
                InlineQueryResultArticle(id="wh_f", title="همسة لأول شخص", description="أول شخص فقط", input_message_content=InputTextMessageContent("🔒 همسة لأول شخص", parse_mode="HTML"), reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔓 قراءة", callback_data=f"wh_first_{txt}")]])),
                InlineQueryResultArticle(id="wh_a", title="همسة للجميع", description="للجميع", input_message_content=InputTextMessageContent("🔒 همسة للجميع", parse_mode="HTML"), reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔓 قراءة", callback_data=f"wh_all_{txt}")]]))
            ]
    else:
        res.extend([
            InlineQueryResultArticle(id="kiss", title="تحدي قوة البوسة 💋", description=f"من {name}", input_message_content=InputTextMessageContent(f"يريد {link} قياس بوستك 💋", parse_mode="HTML"), reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("✅ موافق", callback_data=f"iagree_kiss_{sid}")],[InlineKeyboardButton("❌ رفض", callback_data=f"irefuse_{sid}")]])),
            InlineQueryResultArticle(id="hug", title="تحدي قوة الحضنة 🫂", description=f"من {name}", input_message_content=InputTextMessageContent(f"يريد {link} قياس حضنتك 🫂", parse_mode="HTML"), reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("✅ موافق", callback_data=f"iagree_hug_{sid}")],[InlineKeyboardButton("❌ رفض", callback_data=f"irefuse_{sid}")]])),
            InlineQueryResultArticle(id="love", title="تحدي نسبة الحب ❤️", description=f"من {name}", input_message_content=InputTextMessageContent(f"يريد {link} قياس الحب ❤️", parse_mode="HTML"), reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("✅ موافق", callback_data=f"iagree_love_{sid}")],[InlineKeyboardButton("❌ رفض", callback_data=f"irefuse_{sid}")]])),
            InlineQueryResultArticle(id="friendship", title="تحدي الصداقة 💘", description=f"من {name}", input_message_content=InputTextMessageContent(f"يريد {link} قياس الصداقة 💘", parse_mode="HTML"), reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("✅ موافق", callback_data=f"iagree_friendship_{sid}")],[InlineKeyboardButton("❌ رفض", callback_data=f"irefuse_{sid}")]])),
            InlineQueryResultArticle(id="crush", title="تحدي الاعجاب 🌚", description=f"من {name}", input_message_content=InputTextMessageContent(f"يريد {link} قياس الاعجاب 🌚", parse_mode="HTML"), reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("✅ موافق", callback_data=f"iagree_crush_{sid}")],[InlineKeyboardButton("❌ رفض", callback_data=f"irefuse_{sid}")]])),
            InlineQueryResultArticle(id="missing", title="تحدي الاشتياق ☹️", description=f"من {name}", input_message_content=InputTextMessageContent(f"يريد {link} قياس الاشتياق ☹️", parse_mode="HTML"), reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("✅ موافق", callback_data=f"iagree_missing_{sid}")],[InlineKeyboardButton("❌ رفض", callback_data=f"irefuse_{sid}")]])),
        ])
    await update.inline_query.answer(results=res, cache_time=0, is_personal=True)

async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    u = update.effective_user
    if not u or u.id in load_banned(): return
    us = load_users()
    if u.id not in us: us.add(u.id); save_users(us)
    if not await is_subscribed(context.bot, u.id):
        await update.message.reply_text("⚠️ اشترك بالقنوات أولاً:", reply_markup=fsub_kb(), parse_mode="HTML"); return
    context.bot_data[str(u.id)] = {"name": u.full_name, "username": u.username}
    await update.message.reply_text("اهلا بكم في بوت الالعاب والخدمات 💘\n\nاضغط على القسم الذي تريد استخدامه من الاسفل 👇:", reply_markup=main_menu_kb(), parse_mode="HTML")

async def callback_router(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    q = update.callback_query
    d = q.data or ""
    u = q.from_user
    mid = q.inline_message_id or (str(q.message.message_id) if q.message else "private")
    
    if u.id in load_banned():
        await q.answer("❌ محظور", show_alert=True); return

    if d == "check_fsub":
        if await is_subscribed(context.bot, u.id):
            await q.answer("✅ تم", show_alert=True)
            await q.edit_message_text("اهلا بكم في بوت الالعاب والخدمات 💘\n\nاضغط على القسم الذي تريد استخدامه من الاسفل 👇:", reply_markup=main_menu_kb(), parse_mode="HTML")
        else: await q.answer("❌ لم تشترك", show_alert=True)
        return

    if d == "back_to_main":
        await q.answer(); await q.edit_message_text("اهلا بكم في بوت الالعاب والخدمات 💘\n\nاضغط على القسم الذي تريد استخدامه من الاسفل 👇:", reply_markup=main_menu_kb(), parse_mode="HTML"); return
    elif d == "menu_measurements":
        await q.answer(); await q.edit_message_text("📏 قسم القياسات\nاختر:", reply_markup=measurements_kb(), parse_mode="HTML"); return
    elif d == "menu_games":
        await q.answer(); await q.edit_message_text("🎮 قسم الألعاب\nاختر:", reply_markup=games_kb(), parse_mode="HTML"); return
    elif d == "menu_whisper":
        await q.answer(); await q.edit_message_text("📨 قسم الهمسة\nاضغط الزر:", reply_markup=whisper_kb(), parse_mode="HTML"); return
    elif d == "menu_youtube":
        await q.answer(); await q.edit_message_text("🎵 قسم اليوتيوب\nاضغط الزر:", reply_markup=youtube_kb(), parse_mode="HTML"); return

    if d.startswith("xo_join_"):
        p = d.split("_"); rid, sid = p[2], p[3]
        if str(u.id) == sid: await q.answer("⚠️ ما تكدر تلعب ويا نفسك", show_alert=True); return
        gk = f"xo_{rid}"; g = context.bot_data.get(gk)
        if g: await q.answer("⚠️ اللعبة بدأت!", show_alert=True); return
        context.bot_data[gk] = {"p1": sid, "p2": str(u.id), "turn": sid, "board": [""]*9}
        n1 = context.bot_data.get(sid,{}).get("name","لاعب1"); n2 = u.full_name
        await q.answer()
        await q.edit_message_text(f"الآن الجولة بين\n{n1} (❌)، {n2} (⭕️)\n\nالآن دور: {n1}", reply_markup=get_xo_kb([""]*9, rid), parse_mode="HTML"); return

    if d.startswith("xo_move_"):
        p = d.split("_"); rid, idx = p[2], int(p[3]); gk = f"xo_{rid}"; g = context.bot_data.get(gk)
        if not g: await q.answer("⚠️ اللعبة انتهت", show_alert=True); return
        if g["turn"] != str(u.id): await q.answer("⚠️ مو دورك", show_alert=True); return
        if g["board"][idx]: await q.answer("⚠️ مشغول", show_alert=True); return
        sym = "❌" if g["turn"] == g["p1"] else "⭕️"
        g["board"][idx] = sym; g["turn"] = g["p2"] if g["turn"] == g["p1"] else g["p1"]
        wins = [[0,1,2],[3,4,5],[6,7,8],[0,3,6],[1,4,7],[2,5,8],[0,4,8],[2,4,6]]
        win = False
        for w in wins:
            if g["board"][w[0]] == g["board"][w[1]] == g["board"][w[2]] != "": win = True; break
        n1 = context.bot_data.get(g["p1"],{}).get("name","لاعب1"); n2 = context.bot_data.get(g["p2"],{}).get("name","لاعب2")
        if win:
            wn = n1 if sym == "❌" else n2
            await q.answer(); await q.edit_message_text(f"🎉 فاز {wn}!\n\nنهاية اللعبة", reply_markup=get_xo_kb(g["board"], rid), parse_mode="HTML"); del context.bot_data[gk]; return
        if "" not in g["board"]:
            await q.answer(); await q.edit_message_text("🤝 تعادل!", reply_markup=get_xo_kb(g["board"], rid), parse_mode="HTML"); del context.bot_data[gk]; return
        tn = n1 if g["turn"] == g["p1"] else n2
        await q.answer(); await q.edit_message_text(f"الآن دور: {tn}", reply_markup=get_xo_kb(g["board"], rid), parse_mode="HTML"); return

    if d.startswith("wh_first_") or d.startswith("wh_all_") or d.startswith("wh_open_"):
        if d.startswith("wh_first_"):
            key = f"wh_{mid}"
            if context.bot_data.get(key): await q.answer("⚠️ سبقك أحد!", show_alert=True); return
            context.bot_data[key] = True
            txt = d.replace("wh_first_", "")
            await q.answer(txt, show_alert=True); await q.edit_message_reply_markup(reply_markup=None); return
        elif d.startswith("wh_all_"):
            txt = d.replace("wh_all_", ""); await q.answer(txt, show_alert=True); return
        elif d.startswith("wh_open_"):
            txt = d.replace("wh_open_", ""); await q.answer(txt, show_alert=True); return

async def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(InlineQueryHandler(handle_inline))
    app.add_handler(CallbackQueryHandler(callback_router))
    print("البوت شغال...")
    await app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
