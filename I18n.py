"""Traduzione delle pagine: italiano -> inglese (en) e cinese (zh).
Quando trovi una frase italiana che resta non tradotta, aggiungila qui sotto:
  "frase italiana": ("English", "中文"),
"""
import re

TRAD = {
    # titoli pagine
    "Calcolatore di efficienza energetica per smart home": ("Smart home energy efficiency calculator", "智能家居能源效率计算器"),
    "Calcolatore di efficienza energetica": ("Energy efficiency calculator", "能源效率计算器"),
    "Calcola l'efficienza energetica della tua casa!": ("Calculate your home's energy efficiency!", "计算你家的能源效率！"),
    "Prendi l'iniziativa e risolvi il problema del consumo eccessivo di energia.":
        ("Take the initiative and solve the problem of excessive energy use.", "主动行动，解决能源过度消耗的问题。"),
    "Prendi l'iniziativa e risolvi il problema del consumo eccessivo di energia!":
        ("Take the initiative and solve the problem of excessive energy use!", "主动行动，解决能源过度消耗的问题！"),
    # benvenuto / accesso / registrazione
    "Per iniziare, accedi oppure crea un account.": ("To get started, sign in or create an account.", "开始之前，请登录或创建账户。"),
    "Crea account": ("Create account", "创建账户"),
    "Crea il tuo account: ti mandiamo un'email di benvenuto.":
        ("Create your account: we will send you a welcome email.", "创建你的账户：我们会给你发一封欢迎邮件。"),
    "Inserisci la tua email e la tua password.": ("Enter your email and your password.", "请输入你的邮箱和密码。"),
    "Non hai un account?": ("Don't have an account?", "还没有账户？"),
    "Password dimenticata?": ("Forgot your password?", "忘记密码了？"),
    "Registrati": ("Sign up", "注册"),
    "Accedi con un altro account": ("Sign in with another account", "用另一个账户登录"),
    "Accedi": ("Sign in", "登录"),
    "Password": ("Password", "密码"),
    "Email:": ("Email:", "邮箱："),
    "Email": ("Email", "邮箱"),
    "Invia": ("Send", "发送"),
    "Continua": ("Continue", "继续"),
    "Nome": ("First name", "名"),
    "Cognome": ("Last name", "姓"),
    "Password (almeno 8 caratteri)": ("Password (at least 8 characters)", "密码（至少8个字符）"),
    "Ripeti la password": ("Repeat the password", "再次输入密码"),
    "Codice fiscale (è scritto sulla tessera sanitaria)": ("Tax code (it is written on the health card)", "税号 Codice fiscale（写在健康卡上）"),
    "Non lo so, calcolalo": ("I don't know it, calculate it", "我不知道，帮我计算"),
    "Data di nascita": ("Date of birth", "出生日期"),
    "Sesso": ("Sex", "性别"),
    "Maschio": ("Male", "男"),
    "Femmina": ("Female", "女"),
    "Comune di nascita": ("Place of birth", "出生地"),
    "Altro (inserisco il codice)": ("Other (I enter the code)", "其他（我输入代码）"),
    'Codice del comune (solo se hai scelto "Altro", es. L407)': ('Town code (only if you chose "Other", e.g. L407)', "城市代码（仅在选择“其他”时填写，例如 L407）"),
    "Il tuo codice fiscale:": ("Your tax code:", "你的税号："),
    # password dimenticata
    "Password dimenticata": ("Forgot password", "忘记密码"),
    "Scrivi la tua email: ti mandiamo un link per scegliere una nuova password.":
        ("Enter your email: we will send you a link to choose a new password.", "输入你的邮箱：我们会发给你一个设置新密码的链接。"),
    "Invia il link": ("Send the link", "发送链接"),
    "Torna all'accesso": ("Back to sign in", "返回登录"),
    "Nuova password": ("New password", "新密码"),
    "Scegli una nuova password": ("Choose a new password", "请设置新密码"),
    "Nuova password (almeno 8 caratteri)": ("New password (at least 8 characters)", "新密码（至少8个字符）"),
    "Ripeti la nuova password": ("Repeat the new password", "再次输入新密码"),
    "Salva la password": ("Save password", "保存密码"),
    "Chiedi un nuovo link": ("Ask for a new link", "重新获取链接"),
    "Il link non è valido o è scaduto.": ("The link is not valid or has expired.", "链接无效或已过期。"),
    "Se l'email è registrata, ti abbiamo mandato un link per reimpostare la password. Controlla anche lo spam. Il link vale 1 ora.":
        ("If the email is registered, we sent you a link to reset your password. Check your spam folder too. The link is valid for 1 hour.",
         "如果该邮箱已注册，我们已发送重置密码的链接。请也检查垃圾邮件箱。链接1小时内有效。"),
    "Password cambiata! Ora puoi accedere.": ("Password changed! You can now sign in.", "密码已修改！现在可以登录了。"),
    # messaggi di errore / ok
    "Email o password sbagliata.": ("Wrong email or password.", "邮箱或密码错误。"),
    "La password deve avere almeno 8 caratteri.": ("The password must have at least 8 characters.", "密码至少需要8个字符。"),
    "Le due password non sono uguali.": ("The two passwords are not the same.", "两次输入的密码不一致。"),
    "Email non valida.": ("Invalid email.", "邮箱无效。"),
    "Questa email è già registrata. Usa «Accedi».": ("This email is already registered. Use «Sign in».", "该邮箱已注册。请使用“登录”。"),
    "Il codice fiscale non è valido. Controlla, oppure spunta «Non lo so, calcolalo».":
        ("The tax code is not valid. Check it, or tick «I don't know it, calculate it».", "税号无效。请检查，或勾选“我不知道，帮我计算”。"),
    "Registrazione ok, ma non sono riuscito a inviare l'email.": ("Registration ok, but I could not send the email.", "注册成功，但邮件发送失败。"),
    "(Invio email non configurato.)": ("(Email sending not configured.)", "（尚未配置邮件发送。）"),
    "Scrivi un messaggio prima di inviare.": ("Write a message before sending.", "发送前请先写点内容。"),
    "Messaggio ricevuto, grazie! Ti risponderemo presto.": ("Message received, thank you! We will reply soon.", "已收到你的留言，谢谢！我们会尽快回复。"),
    "Ti abbiamo inviato un'email di benvenuto.": ("We sent you a welcome email.", "我们已给你发了一封欢迎邮件。"),
    # account
    "Qui trovi i tuoi calcoli, i tuoi dati e come contattarci.":
        ("Here you find your calculations, your data and how to contact us.", "在这里可以查看你的计算记录、个人信息以及联系我们的方式。"),
    "Il tuo account": ("Your account", "你的账户"),
    "La tua cronologia di calcoli": ("Your calculation history", "你的计算记录"),
    "Non hai ancora fatto nessun calcolo.": ("You have not done any calculation yet.", "你还没有做过任何计算。"),
    "Fai il primo!": ("Do the first one!", "来做第一次吧！"),
    "Data": ("Date", "日期"),
    "Casa": ("Home", "房屋"),
    "Lampade": ("Lights", "灯"),
    "Dispositivi": ("Devices", "设备"),
    "Risultato": ("Result", "结果"),
    "Le tue informazioni": ("Your information", "你的信息"),
    "Codice fiscale:": ("Tax code:", "税号："),
    "Registrato il:": ("Registered on:", "注册时间："),
    "Nome:": ("Name:", "姓名："),
    "Esci (sign out)": ("Sign out", "退出登录"),
    "Crea un altro account": ("Create another account", "创建另一个账户"),
    "Torna al calcolatore": ("Back to the calculator", "返回计算器"),
    "Amministratore": ("Administrator", "管理员"),
    "Contact us": ("Contact us", "联系我们"),
    "Hai una domanda o un suggerimento? Scrivici:": ("Do you have a question or a suggestion? Write to us:", "有问题或建议吗？给我们留言："),
    "Il tuo messaggio...": ("Your message...", "你的留言……"),
    "Invia messaggio": ("Send message", "发送留言"),
    # calcolatore
    "Selezionare le dimensioni della casa:": ("Select the size of your home:", "请选择房屋大小："),
    "Casa piccola": ("Small home", "小房子"),
    "Casa media": ("Medium home", "中等房子"),
    "Casa grande": ("Large home", "大房子"),
    "2-4 lampadine": ("2-4 light bulbs", "2-4个灯泡"),
    "4-6 lampadine": ("4-6 light bulbs", "4-6个灯泡"),
    "8+ lampadine": ("8+ light bulbs", "8个以上灯泡"),
    "3-5 dispositivi": ("3-5 devices", "3-5个设备"),
    "6-8 dispositivi": ("6-8 devices", "6-8个设备"),
    "10+ dispositivi": ("10+ devices", "10个以上设备"),
    "Selezionare il numero di lampadine:": ("Select the number of light bulbs:", "请选择灯泡数量："),
    "Selezionare il numero di dispositivi:": ("Select the number of devices:", "请选择设备数量："),
    "Selezionare il numero di dispositivi elettronici:": ("Select the number of electronic devices:", "请选择电子设备数量："),
    "Selezionare il numero di lampadine nella casa:": ("Select the number of light bulbs in the house:", "请选择房子里的灯泡数量："),
    "Selezionare il numero di lampade presenti in casa:": ("Select the number of lamps in the house:", "请选择家中的灯具数量："),
    "Specificare il numero di dispositivi che utilizzano energia elettrica:":
        ("Specify the number of devices that use electricity:", "请填写使用电力的设备数量："),
    "La nostra eco-build!": ("Our eco-build!", "我们的生态建筑方案！"),
    "La nostra eco-build": ("Our eco-build", "我们的生态建筑方案"),
    "L'efficienza energetica della tua casa è nella media!":
        ("Your home's energy efficiency is average!", "你家的能源效率处于平均水平！"),
    "L'efficienza energetica della tua casa è inferiore alla media!":
        ("Your home's energy efficiency is below average!", "你家的能源效率低于平均水平！"),
    "Fai un altro calcolo": ("Do another calculation", "再算一次"),
    "Cambia casa": ("Change home", "更换房屋"),
    "Lampadine": ("Light bulbs", "灯泡"),
    "Eco-build": ("Eco-build", "生态建筑"),
    # risultato
    "L'efficienza energetica della casa:": ("The home's energy efficiency:", "房屋的能源效率："),
    "Il tuo risultato:": ("Your result:", "你的结果："),
    "La tua casa è notevolmente efficiente quando si tratta di consumo energetico!":
        ("Your home is remarkably efficient when it comes to energy consumption!", "你的房子在能源消耗方面非常高效！"),
}

# frasi con parti variabili (es. il nome della persona): (modello, inglese, cinese)
REGEX = [
    (r"Ciao ([^<!]+)!", r"Hi \1!", r"你好，\1！"),
    (r"Grazie ([^<!]+)! Ti abbiamo inviato un'email di benvenuto\.",
     r"Thank you \1! We sent you a welcome email.", r"谢谢你，\1！我们已给你发了一封欢迎邮件。"),
    (r"Grazie ([^<!]+)! \(Invio email non configurato\.\)",
     r"Thank you \1! (Email sending not configured.)", r"谢谢你，\1！（尚未配置邮件发送。）"),
]

_INDICE = {"en": 0, "zh": 1}
_CHIAVI = sorted(TRAD, key=len, reverse=True)


def _sostituisci(parte, it, nuovo):
    # la parola intera soltanto: "Casa" non deve cambiare dentro "EcoCasa"
    for forma in (it, it.replace("'", "&#39;")):
        modello = re.escape(forma)
        if forma[0].isalnum():
            modello = r"(?<!\w)" + modello
        if forma[-1].isalnum():
            modello += r"(?!\w)"
        testo = nuovo.replace("'", "&#39;") if "&#39;" in forma else nuovo
        parte = re.sub(modello, lambda m: testo, parte)
    return parte


def traduci(html, lingua):
    i = _INDICE[lingua]
    # il testo tra <style> e <script> non si tocca
    parti = re.split(r"(<style.*?</style>|<script.*?</script>)", html, flags=re.S)
    for n, parte in enumerate(parti):
        if parte.startswith(("<style", "<script")):
            continue
        for rx, en, zh in REGEX:
            parte = re.sub(rx, (en, zh)[i], parte)
        for it in _CHIAVI:
            parte = _sostituisci(parte, it, TRAD[it][i])
        parti[n] = parte
    return "".join(parti).replace('<html lang="it">', f'<html lang="{"zh-CN" if lingua == "zh" else lingua}">')


# email
EMAIL_BENVENUTO = {
    "en": ("Welcome to EcoCasa!",
           "Hi {nome},\n\nthank you for signing up to the EcoCasa energy efficiency calculator.\n"
           "Now you can find out how much your home consumes and how to save.\n\nSee you soon!\nThe EcoCasa team"),
    "zh": ("欢迎来到 EcoCasa！",
           "{nome}，你好！\n\n感谢你注册 EcoCasa 能源效率计算器。\n"
           "现在你可以了解自己的房子消耗多少能源，以及如何节能。\n\n期待再见！\nEcoCasa 团队"),
}
EMAIL_RESET = {
    "en": ("EcoCasa - reset your password",
           "Hi {nome},\n\nclick this link to choose a new password (valid for 1 hour):\n{link}\n\n"
           "If you did not ask for it, ignore this email: nothing changes.\nThe EcoCasa team"),
    "zh": ("EcoCasa - 重置密码",
           "{nome}，你好！\n\n请点击下面的链接设置新密码（1小时内有效）：\n{link}\n\n"
           "如果不是你本人操作，请忽略这封邮件，什么都不会改变。\nEcoCasa 团队"),
}
