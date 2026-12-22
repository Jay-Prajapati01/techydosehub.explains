import json
S=[
("hook","in",["agla","keyboard"],"Main bolta hu, 'Main ghar ja...' agla word dimaag mein aaya? Keyboard ko bhi wahi pata hai!","मैं बोलता हूँ, 'मैं घर जा...' अगला word दिमाग में आया? Keyboard को भी वही पता है!"),
("question","out",["teen","sawaal"],"Teen sawaal: agla word, typo, aur phone mujhe jaanta kaise?","तीन सवाल: अगला word, typo, और फ़ोन मुझे जानता कैसे?"),
("ident","in",[],"Aaj hai Day 8, hamari series Tech You Can Actually See ka!","आज है Day 8, हमारी series Tech You Can Actually See का!"),
("corpus","out",["arabon","probability"],"Phone ne arabon sentences padhe hain. 'Main ghar' ke baad 'ja' sabse zyada aata hai.","फ़ोन ने अरबों sentences पढ़े हैं. 'मैं घर' के बाद 'जा' सबसे ज़्यादा आता है."),
("chips","in",["probability","teen"],"Har word ki probability banti hai. Top teen keyboard ke upar chips mein dikhte hain.","हर word की probability बनती है. Top तीन keyboard के ऊपर chips में दिखते हैं."),
("typo","out",["teh","dictionary"],"Ab typo! 'teh' likha, dictionary mein nahi mila, toh 'the' ban gaya.","अब typo! 'teh' लिखा, dictionary में नहीं मिला, तो 'the' बन गया."),
("keymap","in",["bagal","keys"],"Bagal ki key daba di? Phone keys ki doori naapta hai. 'r' aur 'e' paas hain!","बगल की key दबा दी? फ़ोन keys की दूरी नापता है. 'r' और 'e' पास हैं!"),
("learn","out",["slang","seekhta"],"Ye aapke phone par seekhta hai. Aapki slang, dost ke naam, sab yaad!","ये आपके फ़ोन पर सीखता है. आपकी slang, दोस्त के नाम, सब याद!"),
("why","in",["tez","galtiyan"],"Isse typing tez, galtiyan kam, aur sentence kuch tap mein ban jaata hai.","इससे typing तेज़, गलतियाँ कम, और sentence कुछ tap में बन जाता है."),
("payoff","out",["raaz"],"Bahut saara text, probability, aur aapki aadat. Yahi hai autocorrect ka raaz!","बहुत सारा text, probability, और आपकी आदत. यही है autocorrect का राज़!"),
("end","in",["shazam","follow"],"Kal dekhenge, Shazam gaana 5 second mein kaise pehchanta hai. Follow karna mat bhoolna!","कल देखेंगे, Shazam गाना 5 second में कैसे पहचानता है. फ़ॉलो करना मत भूलना!"),
]
out=[]
for i,(v,z,e,t,tts) in enumerate(S,1):
    assert len(t.split())==len(tts.split()),(i,len(t.split()),len(tts.split()))
    out.append(dict(id=i,visual=v,zoom=z,emphasis=e,text=t,tts=tts))
json.dump(out,open("scenes.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
