import json
# (chapter, on-screen Roman text, Devanagari for the voice)
S = [
 (0,"Ek saal mein phone mehenge. Feature wahi, price tag naya!","एक साल में फ़ोन महंगे। फ़ीचर वही, प्राइस टैग नया!"),
 (0,"Techarc report: India mein smartphone lagbhag 17 percent mehenge. Budget phones toh 22 percent!","टेकआर्क रिपोर्ट: इंडिया में स्मार्टफ़ोन लगभग सत्रह परसेंट महंगे। बजट फ़ोन तो बाईस परसेंट!"),
 (0,"Badi wajah? Ek chhoti si chip: memory.","बड़ी वजह? एक छोटी सी चिप: मेमोरी।"),
 (0,"Sasta phone zyada kyun pisa? Uski keemat mein memory ka hissa bada hai.","सस्ता फ़ोन ज़्यादा क्यों पिसा? उसकी कीमत में मेमोरी का हिस्सा बड़ा है।"),
 (1,"RAM aapke phone ki study table hai. Jo app khula, woh table par.","रैम आपके फ़ोन की स्टडी टेबल है। जो ऐप खुला, वो टेबल पर।"),
 (1,"Table chhoti, toh purana app hatao, aur dobara load karo.","टेबल छोटी, तो पुराना ऐप हटाओ, और दोबारा लोड करो।"),
 (1,"Storage almari hai: badi, par dheemi. RAM tez hai, par phone band toh saaf.","स्टोरेज अलमारी है: बड़ी, पर धीमी। रैम तेज़ है, पर फ़ोन बंद तो साफ़।"),
 (2,"Yeh chips badi factories mein silicon wafer par banti hain.","ये चिप्स बड़ी फ़ैक्ट्रियों में सिलिकॉन वेफ़र पर बनती हैं।"),
 (2,"Ek wafer se sainkdon chips kat-ti hain. Jitne wafer, utni memory.","एक वेफ़र से सैंकड़ों चिप्स कटती हैं। जितने वेफ़र, उतनी मेमोरी।"),
 (2,"Capacity limited hai. Ab do grahak line mein hain: aapka phone, aur AI server.","कैपेसिटी लिमिटेड है। अब दो ग्राहक लाइन में हैं: आपका फ़ोन, और एआई सर्वर।"),
 (3,"AI ko chahiye HBM: memory ki multi-storey building.","एआई को चाहिए एचबीएम: मेमोरी की मल्टी-स्टोरी बिल्डिंग।"),
 (3,"Ek HBM bit, normal RAM se lagbhag teen guna wafer kha sakta hai.","एक एचबीएम बिट, नॉर्मल रैम से लगभग तीन गुना वेफ़र खा सकता है।"),
 (3,"AI companies zyada paisa deti hain, toh factories ka rukh udhar.","एआई कंपनियाँ ज़्यादा पैसा देती हैं, तो फ़ैक्ट्रियों का रुख़ उधर।"),
 (3,"Asar sirf phone par nahi: laptop aur gaadiyon tak pahunch raha hai.","असर सिर्फ़ फ़ोन पर नहीं: लैपटॉप और गाड़ियों तक पहुँच रहा है।"),
 (4,"Nayi factory banne mein saalon lagte hain.","नई फ़ैक्ट्री बनने में सालों लगते हैं।"),
 (4,"Counterpoint ka andaaza: phone 2027 tak, shayad 2028 ki shuruaat tak mehenge.","काउंटरपॉइंट का अंदाज़ा: फ़ोन दो-हज़ार-सत्ताईस तक, शायद अट्ठाईस की शुरुआत तक महंगे।"),
 (5,"Toh karein kya? Phone theek hai, toh chalate raho. Zaroorat hai, toh offers compare karke lo.","तो करें क्या? फ़ोन ठीक है, तो चलाते रहो। ज़रूरत है, तो ऑफ़र्स कम्पेयर करके लो।"),
 (5,"Aur sirf bada number dekh ke RAM par paisa mat udao.","और सिर्फ़ बड़ा नंबर देख के रैम पर पैसा मत उड़ाओ।"),
 (5,"Aapne phone kab badla tha? Comment karo, aur subscribe!","आपने फ़ोन कब बदला था? कमेंट करो, और सब्सक्राइब!"),
]
out=[{"id":i+1,"ch":c,"text":t,"tts":v} for i,(c,t,v) in enumerate(S)]
bad=[(s["id"],len(s["text"].split()),len(s["tts"].split())) for s in out if len(s["text"].split())!=len(s["tts"].split())]
n=sum(len(s["tts"]) for s in out)
print("chars",n,"mismatch",bad)
json.dump(out,open("scenes.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
